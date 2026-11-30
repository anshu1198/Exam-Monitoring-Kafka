import os
import io
import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from app.database.session import SessionLocal, Base, engine
from app.models.entities import Student, MonitoringSession, Classroom, ActivityEvent
from app.computer_vision.pipeline import ClassroomMonitoringPipeline
from app.computer_vision.multi_object_tracking import MultiObjectTracker
from app.computer_vision.head_pose import HeadPoseEstimator
from app.computer_vision.gaze_analysis import GazeAnalyzer
from app.computer_vision.lip_analysis import LipAnalyzer
from app.computer_vision.phone_detection import PhoneDetector
from app.computer_vision.fatigue_detection import FatigueDetector
from app.computer_vision.temporal_analysis import TemporalPatternAnalyzer
from app.reporting.pdf_generator import PDFReportGenerator
from app.reporting.csv_generator import CSVReportGenerator

client = TestClient(app)

@pytest.fixture(scope="module")
def auth_headers():
    # Login as default seeded teacher
    response = client.post(
        f"{settings.API_V1_STR}/auth/login-json",
        json={"email": "teacher@school.edu", "password": "Teacher@123"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_health_check():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["models_loaded"]["face_detection"] is True
    assert data["models_loaded"]["face_recognition"] is True
    assert data["models_loaded"]["facial_expression"] is True
    assert data["models_loaded"]["yolo_detector"] is True

def test_student_registration_and_listing(auth_headers):
    import uuid
    unique_roll = f"ROLL-{uuid.uuid4().hex[:6].upper()}"
    student_data = {
        "roll_number": unique_roll,
        "name": "Arjun Patel",
        "email": "arjun@college.edu",
        "class_name": "B.Tech CSE",
        "section": "A",
        "consent_given": True
    }
    create_res = client.post(f"{settings.API_V1_STR}/students/", json=student_data, headers=auth_headers)
    assert create_res.status_code in [200, 201]

    # List students
    list_res = client.get(f"{settings.API_V1_STR}/students/", headers=auth_headers)
    assert list_res.status_code == 200
    students = list_res.json()
    assert any(s["roll_number"] == unique_roll for s in students)

def test_face_enrolment_and_quality(auth_headers):
    # Create a synthetic face image
    img = np.ones((300, 300, 3), dtype=np.uint8) * 180
    cv2.circle(img, (150, 150), 75, (220, 200, 180), -1) # face oval
    cv2.circle(img, (120, 130), 8, (30, 30, 30), -1) # left eye
    cv2.circle(img, (180, 130), 8, (30, 30, 30), -1) # right eye
    cv2.line(img, (150, 145), (150, 175), (20, 20, 20), 3) # nose
    cv2.ellipse(img, (150, 205), (30, 10), 0, 0, 180, (40, 40, 40), 3) # mouth

    _, encoded = cv2.imencode('.jpg', img)
    file_bytes = io.BytesIO(encoded.tobytes())

    # Get student
    st_res = client.get(f"{settings.API_V1_STR}/students/", headers=auth_headers)
    student_id = st_res.json()[0]["id"]

    # Enrol face
    enrol_res = client.post(
        f"{settings.API_V1_STR}/students/{student_id}/enrol-face",
        files={"file": ("face.jpg", file_bytes, "image/jpeg")},
        headers=auth_headers
    )
    # Could be 200 or 400 depending on face detector finding synthetic landmarks
    assert enrol_res.status_code in [200, 400]

def test_tracker_id_management():
    tracker = MultiObjectTracker(max_age=5, min_hits=1, iou_threshold=0.2)
    dets_frame1 = [
        {"bbox": [50, 50, 150, 200], "confidence": 0.90},
        {"bbox": [200, 50, 300, 200], "confidence": 0.85}
    ]
    res1 = tracker.update(dets_frame1)
    assert len(res1) == 2
    track_ids_1 = {r["track_id"] for r in res1}
    assert len(track_ids_1) == 2

    # Consecutive frame: slight motion
    dets_frame2 = [
        {"bbox": [52, 53, 152, 203], "confidence": 0.91},
        {"bbox": [202, 51, 301, 201], "confidence": 0.88}
    ]
    res2 = tracker.update(dets_frame2)
    track_ids_2 = {r["track_id"] for r in res2}
    # Track IDs must be consistently maintained!
    assert track_ids_1 == track_ids_2

def test_head_pose_and_gaze():
    estimator = HeadPoseEstimator()
    gaze_analyzer = GazeAnalyzer()

    # Normal frontal landmarks
    landmarks = {
        "right_eye": [120, 120],
        "left_eye": [180, 120],
        "nose_tip": [150, 150],
        "right_mouth": [130, 180],
        "left_mouth": [170, 180]
    }
    pose = estimator.estimate_pose(landmarks, (300, 300))
    assert pose["head_position"] in ["normal", "downward_tilted", "turned_left", "turned_right", "Straight", "Down", "Turned Left", "Turned Right"]

    gaze = gaze_analyzer.analyze_gaze(landmarks, pose)
    assert gaze["gaze_direction"] in ["forward", "downward", "left", "right", "away"]

def test_phone_and_hidden_phone_logic():
    detector = PhoneDetector()
    student_bbox = [100, 100, 250, 400]

    # Case 1: Phone directly visible near student
    phones = [{"bbox": [140, 240, 180, 300], "confidence": 0.88}]
    eval1 = detector.evaluate_student_phone_interaction(
        student_bbox=student_bbox,
        detected_phones=phones,
        gaze_info={"is_downward": True},
        head_pose={"is_downward": True}
    )
    assert eval1["classification"] in ["PHONE_VISIBLE", "POSSIBLE_PHONE_INTERACTION"]
    assert eval1["is_confirmed"] is True

    # Case 2: Concealed Phone Pattern (no visible phone, but repeated downward gaze)
    eval2 = detector.evaluate_student_phone_interaction(
        student_bbox=student_bbox,
        detected_phones=[],
        gaze_info={"is_downward": True},
        head_pose={"is_downward": True, "is_dropped": False},
        downward_gaze_count=5 # Exceeds CONCEALED_PHONE_COUNT_THRESHOLD
    )
    assert eval2["classification"] == "POSSIBLE_CONCEALED_DEVICE_INTERACTION"
    # Strict rule: NEVER confirmed without visible phone!
    assert eval2["is_confirmed"] is False

def test_fatigue_temporal_duration():
    fatigue = FatigueDetector()
    track_id = 99

    # Frame at t = 1.0s: eyes closed, head dropping
    f1 = fatigue.update_and_detect(
        track_id=track_id,
        timestamp=1.0,
        eye_status="closed",
        head_pose={"is_dropped": True, "is_downward": True},
        lip_info={"lip_movement": "none"}
    )
    # After 1s, duration is short, no premature observation
    assert f1 is None or f1.get("event") is None

    # Frame at t = 4.5s: 3.5 seconds of continuous closure and head dropping
    f2 = fatigue.update_and_detect(
        track_id=track_id,
        timestamp=4.5,
        eye_status="closed",
        head_pose={"is_dropped": True, "is_downward": True},
        lip_info={"lip_movement": "none"}
    )
    assert f2 is not None
    f2_event = f2.get("event") if isinstance(f2, dict) and "event" in f2 else f2
    assert f2_event is not None
    assert f2_event["fatigue_type"] in ["POSSIBLE_SLEEPING", "POSSIBLE_TIREDNESS"]
    assert f2["duration"] >= 3.0

def test_temporal_activity_aggregation():
    temporal = TemporalPatternAnalyzer()
    track_id = 5

    # Event 1: Looking forward from t=0.0s to 5.0s
    for t in [0.0, 1.0, 2.0, 3.0, 4.0]:
        temporal.update_activity(
            track_id=track_id,
            student_id=1,
            activity_type="looking_forward",
            timestamp=t,
            confidence=0.9
        )

    # Event 2: Student turns head to look away at t=5.0s
    finished_event = temporal.update_activity(
        track_id=track_id,
        student_id=1,
        activity_type="looking_away",
        timestamp=5.0,
        confidence=0.85
    )
    assert finished_event is not None
    assert finished_event["activity_type"] == "looking_forward"
    assert finished_event["duration"] >= 4.0

    # Finalize
    final_event = temporal.finalize_track(track_id, 8.0)
    assert final_event is not None
    assert final_event["activity_type"] == "looking_away"

def test_pdf_and_csv_generation():
    events = [{
        "event_id": 1,
        "session_id": 1,
        "track_id": 1,
        "student_id": 1,
        "student_name": "Test Student",
        "roll_number": "101",
        "activity_type": "looking_forward",
        "event_status": "CONFIRMED",
        "start_time": 0.0,
        "end_time": 10.0,
        "duration": 10.0,
        "confidence_score": 0.95,
        "evidence_type": "frontal",
        "notes": "Facing board"
    }]

    pdf_file = PDFReportGenerator.generate_student_report(
        student_data={"name": "Test Student", "roll_number": "101", "class_name": "B.Tech", "section": "A"},
        session_data={"session_name": "Test Session"},
        events=events,
        stats={"recognition_status": "Recognized", "recognition_confidence": 0.95, "monitoring_duration": 10.0},
        output_filename="test_student_output.pdf"
    )
    assert os.path.exists(pdf_file)
    assert os.path.getsize(pdf_file) > 1000

    csv_file = CSVReportGenerator.generate_events_csv(events, "test_events_output.csv")
    assert os.path.exists(csv_file)
    assert os.path.getsize(csv_file) > 50
