import os
import cv2
import numpy as np
from datetime import datetime, timedelta
from app.database.session import SessionLocal, Base, engine
from app.models.entities import (
    User, Teacher, Classroom, Student, ClassroomStudentAssignment,
    StudentFaceEnrolment, MonitoringSession, StudentTrackingRecord,
    FacialExpressionObservation, FacialBehaviourObservation,
    PhoneDetectionEvent, FatigueDetectionEvent, ActivityEvent,
    ProcessingJob, UserRole, SessionType, SessionStatus, EventStatus
)
from app.core.security import get_password_hash
from app.config import settings

def seed_demo_data():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        print("Seeding demo classroom data...")
        # 1. Teacher & User
        user = db.query(User).filter(User.email == "teacher@school.edu").first()
        if not user:
            user = User(
                email="teacher@school.edu",
                hashed_password=get_password_hash("Teacher@123"),
                full_name="Prof. Sarah Jenkins",
                role=UserRole.TEACHER.value,
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)

            teacher = Teacher(
                user_id=user.id,
                department="Computer Science & Engineering",
                employee_id="TCH-2026-001",
                phone="+1-555-0199"
            )
            db.add(teacher)
            db.commit()
            db.refresh(teacher)
        else:
            teacher = user.teacher

        # 2. Classroom
        classroom = db.query(Classroom).filter(Classroom.code == "CS-402").first()
        if not classroom:
            classroom = Classroom(
                name="B.Tech Computer Science - Room 402",
                code="CS-402",
                section="A",
                room_number="402",
                description="Advanced Artificial Intelligence & Computer Vision Lecture Hall",
                teacher_id=teacher.id if teacher else None
            )
            db.add(classroom)
            db.commit()
            db.refresh(classroom)

        # 3. Students
        demo_students = [
            {"roll": "21", "name": "Rahul Sharma", "email": "rahul.s@college.edu", "class": "B.Tech CSE", "sec": "A"},
            {"roll": "22", "name": "Priya Patel", "email": "priya.p@college.edu", "class": "B.Tech CSE", "sec": "A"},
            {"roll": "23", "name": "Amit Kumar", "email": "amit.k@college.edu", "class": "B.Tech CSE", "sec": "A"},
            {"roll": "24", "name": "Sneha Verma", "email": "sneha.v@college.edu", "class": "B.Tech CSE", "sec": "A"},
            {"roll": "25", "name": "Vikram Singh", "email": "vikram.s@college.edu", "class": "B.Tech CSE", "sec": "A"},
            {"roll": "26", "name": "Ananya Reddy", "email": "ananya.r@college.edu", "class": "B.Tech CSE", "sec": "A"}
        ]

        created_students = []
        for s_info in demo_students:
            st = db.query(Student).filter(Student.roll_number == s_info["roll"]).first()
            if not st:
                st = Student(
                    roll_number=s_info["roll"],
                    name=s_info["name"],
                    email=s_info["email"],
                    class_name=s_info["class"],
                    section=s_info["sec"],
                    consent_given=True,
                    face_enrolled=True
                )
                db.add(st)
                db.commit()
                db.refresh(st)

                # Assign to classroom
                assignment = ClassroomStudentAssignment(classroom_id=classroom.id, student_id=st.id)
                db.add(assignment)

                # Create 128D facial biometric embedding (normalized synthetic embedding for test matching)
                np.random.seed(int(s_info["roll"]))
                raw_embed = np.random.randn(128).astype(np.float32)
                norm_embed = raw_embed / np.linalg.norm(raw_embed)

                enrol = StudentFaceEnrolment(
                    student_id=st.id,
                    embedding_data=norm_embed.tolist(),
                    quality_score=0.94,
                    image_path=None
                )
                db.add(enrol)
                db.commit()

            created_students.append(st)

        # 4. Completed Sample Monitoring Session
        demo_session = db.query(MonitoringSession).filter(MonitoringSession.session_name == "Lecture 10: Deep Learning & Vision (Demo)").first()
        if not demo_session:
            demo_session = MonitoringSession(
                session_name="Lecture 10: Deep Learning & Vision (Demo)",
                classroom_id=classroom.id,
                teacher_id=teacher.id if teacher else None,
                session_type=SessionType.RECORDED.value,
                status=SessionStatus.COMPLETED.value,
                video_source_path=str(settings.UPLOADS_DIR / "videos" / "sample_classroom_demo.mp4"),
                total_frames=200,
                processed_frames=200,
                fps=25.0,
                start_time=datetime.utcnow() - timedelta(minutes=45),
                end_time=datetime.utcnow() - timedelta(minutes=5)
            )
            db.add(demo_session)
            db.commit()
            db.refresh(demo_session)

            # Processing Job record
            job = ProcessingJob(
                session_id=demo_session.id,
                job_type="recorded_video_analysis",
                status="completed",
                progress_percent=100.0,
                current_fps=28.5,
                total_frames=200,
                processed_frames=200,
                started_at=datetime.utcnow() - timedelta(minutes=45),
                completed_at=datetime.utcnow() - timedelta(minutes=40)
            )
            db.add(job)

            # Create realistic StudentTrackingRecords & Activity Events
            # Rahul Sharma (S01, Track 1) - Active learner
            tr1 = StudentTrackingRecord(
                session_id=demo_session.id,
                track_id=1,
                student_id=created_students[0].id,
                first_seen_time=0.0,
                last_seen_time=8.0,
                total_duration=8.0,
                recognition_confidence=0.94,
                is_unknown=False
            )
            db.add(tr1)

            # Priya Patel (S02, Track 2) - Phone observation scenario
            tr2 = StudentTrackingRecord(
                session_id=demo_session.id,
                track_id=2,
                student_id=created_students[1].id,
                first_seen_time=0.0,
                last_seen_time=8.0,
                total_duration=8.0,
                recognition_confidence=0.91,
                is_unknown=False
            )
            db.add(tr2)

            # Amit Kumar (S03, Track 3) - Tiredness cue scenario
            tr3 = StudentTrackingRecord(
                session_id=demo_session.id,
                track_id=3,
                student_id=created_students[2].id,
                first_seen_time=0.0,
                last_seen_time=8.0,
                total_duration=8.0,
                recognition_confidence=0.89,
                is_unknown=False
            )
            db.add(tr3)

            # Unknown Student (Track 4)
            tr4 = StudentTrackingRecord(
                session_id=demo_session.id,
                track_id=4,
                student_id=None,
                first_seen_time=1.0,
                last_seen_time=8.0,
                total_duration=7.0,
                recognition_confidence=0.42,
                is_unknown=True
            )
            db.add(tr4)

            # Activity Events
            events_data = [
                # Rahul Sharma
                {"track_id": 1, "student_id": created_students[0].id, "activity_type": "looking_forward", "event_status": "CONFIRMED", "start": 0.0, "end": 4.5, "dur": 4.5, "conf": 0.92, "notes": "Student directly facing the front board."},
                {"track_id": 1, "student_id": created_students[0].id, "activity_type": "looking_away", "event_status": "CONFIRMED", "start": 4.5, "end": 8.0, "dur": 3.5, "conf": 0.86, "notes": "Head turned right away from board."},

                # Priya Patel
                {"track_id": 2, "student_id": created_students[1].id, "activity_type": "downward_gaze", "event_status": "CONFIRMED", "start": 0.0, "end": 2.5, "dur": 2.5, "conf": 0.88, "notes": "Repeated downward head tilt."},
                {"track_id": 2, "student_id": created_students[1].id, "activity_type": "phone_interaction", "event_status": "CONFIRMED", "start": 2.5, "end": 5.8, "dur": 3.3, "conf": 0.91, "notes": "Visible phone detected with downward gaze interaction."},
                {"track_id": 2, "student_id": created_students[1].id, "activity_type": "concealed_device_cue", "event_status": "POSSIBLE", "start": 5.8, "end": 8.0, "dur": 2.2, "conf": 0.68, "notes": "Repeated downward gaze and hand motion below desk (Device not confirmed)."},

                # Amit Kumar
                {"track_id": 3, "student_id": created_students[2].id, "activity_type": "looking_forward", "event_status": "CONFIRMED", "start": 0.0, "end": 3.0, "dur": 3.0, "conf": 0.89, "notes": "Attentive posture facing front."},
                {"track_id": 3, "student_id": created_students[2].id, "activity_type": "possible_tiredness", "event_status": "POSSIBLE", "start": 3.0, "end": 7.5, "dur": 4.5, "conf": 0.85, "notes": "Prolonged eye closure (>3.5s) and repeated head dropping."},

                # Unknown Student
                {"track_id": 4, "student_id": None, "activity_type": "looking_forward", "event_status": "CONFIRMED", "start": 1.0, "end": 8.0, "dur": 7.0, "conf": 0.78, "notes": "Unregistered student facing front."}
            ]

            for ed in events_data:
                ev = ActivityEvent(
                    session_id=demo_session.id,
                    track_id=ed["track_id"],
                    student_id=ed["student_id"],
                    activity_type=ed["activity_type"],
                    event_status=ed["event_status"],
                    start_time=ed["start"],
                    end_time=ed["end"],
                    duration=ed["dur"],
                    confidence_score=ed["conf"],
                    video_timestamp=ed["start"],
                    notes=ed["notes"]
                )
                db.add(ev)

            # Expression Observations
            expressions_sample = [
                (1, created_students[0].id, "Neutral", 0.88),
                (1, created_students[0].id, "Happy", 0.84),
                (2, created_students[1].id, "Bored-looking", 0.79),
                (2, created_students[1].id, "Confused-like", 0.82),
                (3, created_students[2].id, "Neutral", 0.85),
                (4, None, "Neutral", 0.76)
            ]
            for tr_id, st_id, expr, conf in expressions_sample:
                eo = FacialExpressionObservation(
                    session_id=demo_session.id,
                    track_id=tr_id,
                    student_id=st_id,
                    expression=expr,
                    confidence=conf,
                    video_timestamp=2.0,
                    frame_number=50,
                    status=EventStatus.CONFIRMED.value
                )
                db.add(eo)

            db.commit()
            print("Demo session and observation events seeded successfully.")

    except Exception as e:
        print(f"Error seeding demo data: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_demo_data()

