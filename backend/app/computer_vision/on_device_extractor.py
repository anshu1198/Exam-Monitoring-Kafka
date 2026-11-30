import cv2
import time
import json
import psutil
import numpy as np
from datetime import datetime
from typing import Dict, Any, List, Optional
from app.computer_vision.person_detection import PersonDetector
from app.computer_vision.multi_object_tracking import MultiObjectTracker
from app.computer_vision.face_detection import FaceDetector
from app.computer_vision.head_pose import HeadPoseEstimator
from app.computer_vision.gaze_analysis import GazeAnalyzer
from app.computer_vision.hand_analysis import HandAnalyzer
from app.computer_vision.phone_detection import PhoneDetector

class OnDeviceFeatureExtractor:
    """
    On-Device Computer Vision Feature Extraction Engine.
    Executes deep learning inference strictly on local edge/device hardware,
    extracting lightweight structured metadata and avoiding transmission of raw video streams.
    
    Measures:
    - Frame processing latency
    - Resource consumption (CPU %, RAM MB, edge memory delta)
    - Metadata payload size (bytes transferred vs raw frame size)
    """
    def __init__(self, mode: str = "ON_DEVICE"):
        self.mode = mode # "ON_DEVICE" or "SERVER_SIDE"
        self.person_detector = PersonDetector()
        self.tracker = MultiObjectTracker()
        self.face_detector = FaceDetector()
        self.head_pose_estimator = HeadPoseEstimator()
        self.gaze_analyzer = GazeAnalyzer()
        self.hand_analyzer = HandAnalyzer()
        self.phone_detector = PhoneDetector()
        
        # State & caching
        self.process = psutil.Process()
        self.frame_count = 0
        self.total_extraction_time_ms = 0.0

    def extract_frame_features(
        self,
        frame: np.ndarray,
        frame_idx: int,
        video_timestamp: float,
        session_id: int = 1
    ) -> Dict[str, Any]:
        """
        Processes a single video frame locally.
        Returns compact structured feature dictionary suitable for low-bandwidth Kafka streaming.
        """
        start_time = time.time()
        start_mem = self.process.memory_info().rss / (1024 * 1024) # MB
        
        h, w = frame.shape[:2]
        raw_frame_bytes = frame.nbytes
        
        # 1. Person Detection (YOLO)
        persons = self.person_detector.detect(frame)
        person_count = len(persons)
        
        # 2. Tracking
        tracked_objects = self.tracker.update(persons)
        
        # 3. Phone Detection (YOLO)
        phones = self.phone_detector.detect_phones(frame)
        phone_count = len(phones)
        
        # 4. Face Detection & Head Pose / Gaze on tracked individuals
        faces = self.face_detector.detect(frame)
        
        extracted_students: List[Dict[str, Any]] = []
        for track in tracked_objects:
            track_id = track.get("track_id", 0)
            bbox = track.get("bbox", [0, 0, 0, 0])
            conf = float(track.get("confidence", 0.8))
            
            # Find matching face inside person bounding box
            matching_face = None
            for f in faces:
                fb = f.get("bbox", [0, 0, 0, 0])
                # Center of face inside person bbox
                fc_x = (fb[0] + fb[2]) / 2.0
                fc_y = (fb[1] + fb[3]) / 2.0
                if bbox[0] <= fc_x <= bbox[2] and bbox[1] <= fc_y <= bbox[3]:
                    matching_face = f
                    break
            
            face_features = None
            head_pose = {"pitch": 0.0, "yaw": 0.0, "roll": 0.0, "head_position": "Straight"}
            gaze_info = {"gaze_direction": "forward", "is_looking_away": False, "is_downward": False}
            
            if matching_face:
                landmarks = matching_face.get("landmarks", {})
                head_pose = self.head_pose_estimator.estimate_pose(landmarks, (w, h))
                gaze_info = self.gaze_analyzer.analyze_gaze(landmarks, head_pose)
                face_features = {
                    "face_bbox": matching_face.get("bbox"),
                    "face_confidence": float(matching_face.get("confidence", 0.9)),
                    "landmarks_available": bool(landmarks)
                }

            # Hands crop analysis
            hand_info = {"hands_detected": 0, "hand_activity": "normal"}
            try:
                # Lower portion of person bbox as desk/hand zone
                py1, py2 = int(bbox[1] + (bbox[3] - bbox[1]) * 0.5), int(bbox[3])
                px1, px2 = int(bbox[0]), int(bbox[2])
                if py2 > py1 + 10 and px2 > px1 + 10:
                    hand_crop = frame[py1:py2, px1:px2]
                    hand_info = self.hand_analyzer.detect_hands(hand_crop)
            except Exception:
                pass

            extracted_students.append({
                "student_track_id": track_id,
                "person_bbox": [int(v) for v in bbox],
                "confidence": round(conf, 4),
                "face_features": face_features,
                "head_pose": {
                    "pitch": round(float(head_pose.get("pitch_deg", 0.0)), 2),
                    "yaw": round(float(head_pose.get("yaw_deg", 0.0)), 2),
                    "roll": round(float(head_pose.get("roll_deg", 0.0)), 2),
                    "position": head_pose.get("head_position", "Straight")
                },
                "gaze": {
                    "direction": gaze_info.get("gaze_direction", "forward"),
                    "is_away": bool(gaze_info.get("is_looking_away", False)),
                    "is_downward": bool(gaze_info.get("is_downward", False))
                },
                "hand_activity": hand_info.get("hand_activity", "normal")
            })

        extraction_latency_ms = (time.time() - start_time) * 1000.0
        self.total_extraction_time_ms += extraction_latency_ms
        self.frame_count += 1
        
        end_mem = self.process.memory_info().rss / (1024 * 1024) # MB
        
        feature_payload = {
            "session_id": session_id,
            "frame_number": frame_idx,
            "video_timestamp": round(video_timestamp, 3),
            "timestamp": datetime.utcnow().isoformat(),
            "processing_mode": self.mode,
            "extraction_latency_ms": round(extraction_latency_ms, 2),
            "frame_dimensions": {"width": w, "height": h},
            "person_count": person_count,
            "phone_count": phone_count,
            "phones": [p.get("bbox") for p in phones],
            "students": extracted_students,
            "resource_metrics": {
                "cpu_percent": psutil.cpu_percent(),
                "memory_mb": round(end_mem, 2),
                "memory_delta_mb": round(end_mem - start_mem, 3)
            }
        }
        
        # Serialize to compute bandwidth saving
        payload_json = json.dumps(feature_payload)
        metadata_bytes = len(payload_json.encode('utf-8'))
        bandwidth_reduction_pct = (1.0 - (metadata_bytes / max(raw_frame_bytes, 1))) * 100.0
        
        feature_payload["network_metrics"] = {
            "raw_frame_bytes": raw_frame_bytes,
            "metadata_bytes": metadata_bytes,
            "bandwidth_reduction_pct": round(bandwidth_reduction_pct, 2)
        }
        
        return feature_payload

    def get_summary_metrics(self) -> Dict[str, Any]:
        avg_time = (self.total_extraction_time_ms / self.frame_count) if self.frame_count > 0 else 0.0
        fps = (1000.0 / avg_time) if avg_time > 0 else 0.0
        return {
            "mode": self.mode,
            "frames_processed": self.frame_count,
            "avg_latency_ms": round(avg_time, 2),
            "effective_fps": round(fps, 1),
            "memory_usage_mb": round(self.process.memory_info().rss / (1024 * 1024), 2)
        }
