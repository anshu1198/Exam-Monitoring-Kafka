import cv2
import numpy as np
from typing import List, Dict, Any, Optional
from app.computer_vision.person_detection import PersonDetector
from app.computer_vision.multi_object_tracking import MultiObjectTracker
from app.computer_vision.face_detection import FaceDetector
from app.computer_vision.face_recognition import FaceRecognizer
from app.computer_vision.face_expression import FacialExpressionClassifier
from app.computer_vision.head_pose import HeadPoseEstimator
from app.computer_vision.gaze_analysis import GazeAnalyzer
from app.computer_vision.lip_analysis import LipAnalyzer
from app.computer_vision.hand_analysis import HandAnalyzer
from app.computer_vision.phone_detection import PhoneDetector
from app.computer_vision.fatigue_detection import FatigueDetector
from app.computer_vision.temporal_analysis import TemporalPatternAnalyzer

class ClassroomMonitoringPipeline:
    def __init__(self, enrolled_students: Optional[List[Dict[str, Any]]] = None):
        self.enrolled_students = enrolled_students or []
        
        # Initialize CV sub-modules
        self.person_detector = PersonDetector()
        self.tracker = MultiObjectTracker()
        self.face_detector = FaceDetector()
        self.face_recognizer = FaceRecognizer()
        self.expression_classifier = FacialExpressionClassifier()
        self.head_pose_estimator = HeadPoseEstimator()
        self.gaze_analyzer = GazeAnalyzer()
        self.lip_analyzer = LipAnalyzer()
        self.hand_analyzer = HandAnalyzer()
        self.phone_detector = PhoneDetector()
        self.fatigue_detector = FatigueDetector()
        self.temporal_analyzer = TemporalPatternAnalyzer()
        
        # Performance Caching
        self.cached_visible_phones: List[Dict[str, Any]] = []
        self.last_phone_detection_frame: int = -999
        self.cached_expressions: Dict[int, Dict[str, Any]] = {}
        self.sface_attempts: Dict[int, int] = {}
        self.previous_lower_body_crops: Dict[int, np.ndarray] = {}

    def set_enrolled_students(self, students: List[Dict[str, Any]]):
        self.enrolled_students = students

    def _detect_eye_status(self, landmarks: Optional[Dict[str, list]], frame: np.ndarray, head_pitch: float) -> str:
        """
        Determines whether eyes are open or closed based on contrast, dark pupil presence, and head pitch.
        """
        if head_pitch > 22.0:
            return "Closed"
        if not landmarks or "right_eye" not in landmarks or "left_eye" not in landmarks:
            return "Open"

        re = landmarks["right_eye"]
        le = landmarks["left_eye"]
        eye_dist = float(np.linalg.norm(np.array(re) - np.array(le)))
        if eye_dist < 4.0:
            return "Open"

        h, w = frame.shape[:2]
        closed_votes = 0
        valid_eyes = 0

        for pt in [re, le]:
            ex, ey = int(pt[0]), int(pt[1])
            ew = max(5, int(eye_dist * 0.22))
            eh = max(4, int(eye_dist * 0.16))
            y1, y2 = max(0, ey - eh), min(h, ey + eh)
            x1, x2 = max(0, ex - ew), min(w, ex + ew)
            if (y2 > y1 + 4) and (x2 > x1 + 4):
                valid_eyes += 1
                roi = frame[y1:y2, x1:x2]
                gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) if len(roi.shape) == 3 else roi
                rh, rw = gray.shape
                
                # Sample central area around pupil landmark
                cy1, cy2 = int(rh * 0.20), int(rh * 0.80)
                cx1, cx2 = int(rw * 0.20), int(rw * 0.80)
                center_region = gray[cy1:cy2, cx1:cx2]
                
                overall_mean = float(np.mean(gray))
                center_min = float(np.min(center_region)) if center_region.size > 0 else overall_mean
                
                # In an open eye, the dark pupil/iris provides high relative contrast against eye luminance
                rel_contrast = (overall_mean - center_min) / (overall_mean + 1e-4)
                std_val = float(np.std(gray))
                
                # Closed eyelid is smooth skin with low pupil contrast and low variance
                if rel_contrast < 0.26 or std_val < 14.0:
                    closed_votes += 1

        if valid_eyes == 0:
            return "Open"

        return "Closed" if closed_votes >= (valid_eyes / 2.0) else "Open"

    def process_frame(
        self,
        frame: np.ndarray,
        frame_idx: int,
        timestamp: float,
        annotate: bool = True
    ) -> Dict[str, Any]:
        """
        Processes a single classroom video frame with low latency and high accuracy.
        """
        if frame is None or frame.size == 0:
            return {"frame_idx": frame_idx, "timestamp": timestamp, "tracked_students": [], "completed_events": []}

        h, w = frame.shape[:2]

        # 1. Detect all faces in the frame with YuNet
        face_detections = self.face_detector.detect(frame)

        # 2. Detect all persons with YOLO
        person_detections = self.person_detector.detect(frame)

        # 3. Multi-student fusion:
        # Guarantee every face in view (e.g. laptop webcam or classroom) becomes a tracked student
        all_student_boxes = [p["bbox"] for p in person_detections]
        for face in face_detections:
            fx1, fy1, fx2, fy2 = face["bbox"]
            fc_x = (fx1 + fx2) / 2.0
            fc_y = (fy1 + fy2) / 2.0
            fw = fx2 - fx1
            fh = fy2 - fy1

            has_box = False
            for p_bbox in all_student_boxes:
                px1, py1, px2, py2 = p_bbox
                if (px1 <= fc_x <= px2) and (py1 <= fc_y <= py2):
                    has_box = True
                    break

            if not has_box:
                sx1 = max(0, int(fx1 - fw * 0.55))
                sy1 = max(0, int(fy1 - fh * 0.25))
                sx2 = min(w, int(fx2 + fw * 0.55))
                sy2 = min(h, int(fy2 + fh * 2.6))
                all_student_boxes.append([sx1, sy1, sx2, sy2])
                person_detections.append({
                    "bbox": [sx1, sy1, sx2, sy2],
                    "confidence": face["confidence"],
                    "label": "person"
                })

        # 4. Update multi-object tracking for all students
        tracked_objects = self.tracker.update(person_detections)

        # 5. Detect visible phones immediately on each frame (lightweight 384x288 inference)
        visible_phones = self.phone_detector.detect_phones(frame)
        self.cached_visible_phones = visible_phones
        self.last_phone_detection_frame = frame_idx

        processed_students = []
        newly_completed_events = []

        # 6. Associate detected faces to tracked students mutually exclusively
        assigned_faces = set()
        matched_face_by_track = {}
        for track in tracked_objects:
            p_bbox = track["bbox"]
            px1, py1, px2, py2 = p_bbox
            target_cx = (px1 + px2) / 2.0
            target_cy = py1 + 0.30 * (py2 - py1)

            best_face = None
            best_face_idx = -1
            best_dist = float('inf')

            for f_idx, face in enumerate(face_detections):
                if f_idx in assigned_faces:
                    continue
                fx1, fy1, fx2, fy2 = face["bbox"]
                fc_x = (fx1 + fx2) / 2.0
                fc_y = (fy1 + fy2) / 2.0
                if (px1 <= fc_x <= px2) and (py1 <= fc_y <= (py1 + 0.90 * (py2 - py1))):
                    dist = (fc_x - target_cx) ** 2 + (fc_y - target_cy) ** 2
                    if dist < best_dist:
                        best_dist = dist
                        best_face = face
                        best_face_idx = f_idx

            if best_face is not None:
                matched_face_by_track[track["track_id"]] = best_face
                assigned_faces.add(best_face_idx)

        # 7. Process each tracked student independently
        for track in tracked_objects:
            track_id = track["track_id"]
            p_bbox = track["bbox"]
            px1, py1, px2, py2 = p_bbox

            matched_face = matched_face_by_track.get(track_id)

            # Face Recognition
            recognition_status = "UNKNOWN"
            recognition_conf = 0.0
            student_id = track.get("matched_student_id")
            student_name = f"UNKNOWN_{track_id:03d}"

            face_crop = None
            if matched_face is not None:
                fx1, fy1, fx2, fy2 = matched_face["bbox"]
                face_crop = frame[fy1:fy2, fx1:fx2]
                
                # Check / run identity matching
                if student_id is None and len(self.enrolled_students) > 0:
                    attempts = self.sface_attempts.get(track_id, 0)
                    if attempts < 6 or (frame_idx % 15 == 0):
                        self.sface_attempts[track_id] = attempts + 1
                        raw_face = matched_face.get("raw_face")
                        embedding = self.face_recognizer.extract_embedding(frame, raw_face)
                        if embedding is not None:
                            s_id, s_name, s_conf, is_rec = self.face_recognizer.match_face(
                                embedding, self.enrolled_students
                            )
                            if is_rec and s_id is not None:
                                self.tracker.set_identity(track_id, s_id, s_conf)
                                student_id = s_id
                                student_name = s_name
                                recognition_conf = s_conf
                                recognition_status = "RECOGNIZED"
                            else:
                                recognition_status = "UNKNOWN"
                                recognition_conf = s_conf
                                student_name = f"UNKNOWN_{track_id:03d}"
                elif student_id is not None:
                    recognition_status = "RECOGNIZED"
                    recognition_conf = track.get("recognition_confidence", 0.92)
                    for s in self.enrolled_students:
                        if s["student_id"] == student_id:
                            student_name = s["name"]
                            break
            else:
                recognition_status = "NOT_OBSERVABLE"

            # Facial Landmarks
            landmarks = matched_face["landmarks"] if matched_face is not None else None
            
            # Head & Neck Pose
            head_pose = self.head_pose_estimator.estimate_pose(landmarks, (w, h)) if landmarks else {
                "head_position": "Straight", "neck_position": "Straight",
                "pitch": 0.0, "yaw": 0.0, "roll": 0.0,
                "is_downward": False, "is_away": False, "is_dropped": False
            }

            # Gaze
            gaze_info = self.gaze_analyzer.analyze_gaze(landmarks, head_pose, face_crop)

            # Eye Openness State
            eye_status = self._detect_eye_status(landmarks, frame, head_pose.get("pitch", 0.0))

            # Lip Analysis (Detects "Talking", "Silent", "Yawning")
            lip_info = self.lip_analyzer.analyze_lips(landmarks, frame=frame, face_crop=face_crop, track_id=track_id)

            # Expression Analysis (Cached every 2 frames for speed)
            if face_crop is not None and face_crop.size > 0:
                if (track_id not in self.cached_expressions) or (frame_idx % 2 == 0):
                    pitch_val = head_pose.get("pitch", 0.0)
                    expr_info = self.expression_classifier.classify(
                        face_crop,
                        head_pitch=pitch_val,
                        eye_openness=0.2 if eye_status == "Closed" else 1.0
                    )
                    self.cached_expressions[track_id] = expr_info
                else:
                    expr_info = self.cached_expressions[track_id]
            else:
                expr_info = {
                    "expression": "Neutral",
                    "confidence": 0.80,
                    "description": "Face not observable in this frame.",
                    "is_observable": False
                }

            # Phone Detection Evaluation
            downward_count = self.temporal_analyzer.track_stats[track_id]["downward_gaze_count"]
            phone_eval = self.phone_detector.evaluate_student_phone_interaction(
                student_bbox=p_bbox,
                detected_phones=visible_phones,
                gaze_info=gaze_info,
                head_pose=head_pose,
                downward_gaze_count=downward_count
            )

            # Fatigue & Blinks Detection
            fatigue_res = self.fatigue_detector.update_and_detect(
                track_id=track_id,
                timestamp=timestamp,
                eye_status=eye_status,
                head_pose=head_pose,
                lip_info=lip_info,
                fatigue_threshold_seconds=2.0
            )
            fatigue_event = fatigue_res.get("event")
            blink_count = fatigue_res.get("blink_count", 0)
            is_drowsy = fatigue_res.get("is_drowsy", False)
            fatigue_status = fatigue_res.get("fatigue_status", "normal")

            # Determine Active or Not Active Status and concise reasons
            inactivity_reasons = []
            if is_drowsy or fatigue_status in ["drowsy", "sleeping"]:
                inactivity_reasons.append("Signs of drowsiness or prolonged eye closure detected.")
            if phone_eval["classification"] in ["PHONE_VISIBLE", "POSSIBLE_PHONE_INTERACTION"]:
                inactivity_reasons.append("Mobile phone usage observed in workstation.")
            if head_pose.get("head_position") == "Down" and gaze_info.get("is_downward", False):
                inactivity_reasons.append("Prolonged downward head posture away from lecture.")
            elif head_pose.get("is_away", False):
                inactivity_reasons.append("Frequent looking away from instructor / presentation.")

            # Rule: Student is Not Active if 1 or more specific disengagement indicators trigger
            if len(inactivity_reasons) > 0:
                is_active = False
                activity_status = "Not Active"
                # Keep strictly 1 to 3 reasons
                display_reasons = inactivity_reasons[:3]
            else:
                is_active = True
                activity_status = "Active"
                display_reasons = []

            # Primary Observable Activity for timeline
            if fatigue_event:
                primary_activity = fatigue_event["fatigue_type"].lower()
                event_status = "POSSIBLE"
                evidence = ", ".join(fatigue_event.get("evidence_cues", []))
                notes = f"Fatigue cues observed: {evidence}"
                conf = fatigue_event["confidence"]
            elif phone_eval["classification"] in ["PHONE_VISIBLE", "POSSIBLE_PHONE_INTERACTION"]:
                primary_activity = "phone_visible" if phone_eval["classification"] == "PHONE_VISIBLE" else "phone_interaction"
                event_status = "CONFIRMED"
                evidence = "visible_phone"
                notes = phone_eval["notes"]
                conf = phone_eval["confidence"]
            elif lip_info.get("is_talking", False):
                primary_activity = "speaking"
                event_status = "CONFIRMED"
                evidence = "lip_movement"
                notes = "Student speaking / participating."
                conf = 0.85
            elif head_pose.get("head_position") == "Down":
                primary_activity = "downward_gaze"
                event_status = "CONFIRMED"
                evidence = "head_down"
                notes = "Student looking downward."
                conf = 0.80
            elif head_pose.get("is_away", False):
                primary_activity = "looking_away"
                event_status = "CONFIRMED"
                evidence = f"head_turned_{head_pose.get('head_position')}"
                notes = "Student looking away from board."
                conf = 0.80
            else:
                primary_activity = "looking_forward"
                event_status = "CONFIRMED"
                evidence = "facing_front"
                notes = "Student facing forward toward board."
                conf = 0.85

            finished_event = self.temporal_analyzer.update_activity(
                track_id=track_id,
                student_id=student_id,
                activity_type=primary_activity,
                timestamp=timestamp,
                confidence=conf,
                event_status=event_status,
                evidence_type=evidence,
                notes=notes
            )
            if finished_event:
                newly_completed_events.append(finished_event)

            if expr_info.get("is_observable", True):
                self.temporal_analyzer.track_stats[track_id]["expression_counts"][expr_info["expression"]] += 1

            student_summary = {
                "track_id": track_id,
                "student_id": student_id,
                "student_name": student_name,
                "recognition_status": recognition_status,
                "recognition_confidence": recognition_conf,
                "bbox": p_bbox,
                "face_bbox": matched_face["bbox"] if matched_face else None,
                "expression": expr_info["expression"],
                "expression_confidence": expr_info["confidence"],
                "expression_description": expr_info["description"],
                "gaze": gaze_info["gaze_direction"],
                "head_position": head_pose["head_position"],
                "neck_position": head_pose["neck_position"],
                "eye_status": eye_status,
                "lip_movement": lip_info["lip_movement"],
                "is_talking": lip_info["is_talking"],
                "blink_count": blink_count,
                "is_drowsy": is_drowsy,
                "is_active": is_active,
                "activity_status": activity_status,
                "inactivity_reasons": display_reasons,
                "phone_classification": phone_eval["classification"],
                "phone_confidence": phone_eval["confidence"],
                "primary_activity": primary_activity,
                "fatigue_status": fatigue_status
            }
            processed_students.append(student_summary)

        # 6. Annotate frame
        annotated_frame = None
        if annotate:
            annotated_frame = frame.copy()
            for s in processed_students:
                x1, y1, x2, y2 = s["bbox"]
                # Color: Green for Active, Red/Amber for Not Active
                if s["is_active"]:
                    color = (0, 200, 0) # Green
                else:
                    color = (0, 70, 240) # Red / Amber

                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                
                # Top header bar: Name & Active/Not Active
                act_str = f"[{s['activity_status'].upper()}]"
                header_text = f"{s['student_name']} {act_str} | Lips: {s['lip_movement']} | Eyes: {s['eye_status']} | Blinks: {s['blink_count']}"
                if s['is_drowsy']:
                    header_text += " | DROWSY"
                if s['phone_classification'] != 'NOT_CONFIRMED':
                    header_text += " | PHONE"

                cv2.rectangle(annotated_frame, (x1, max(0, y1 - 24)), (x1 + len(header_text) * 7 + 10, y1), color, -1)
                cv2.putText(
                    annotated_frame, header_text, (x1 + 4, max(14, y1 - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA
                )

                # Sub-badge with Expression, Head & Neck info
                pose_text = f"Expr: {s['expression']} | Head: {s['head_position']} | Neck: {s['neck_position']}"
                cv2.rectangle(annotated_frame, (x1, y2), (x1 + len(pose_text) * 7 + 8, y2 + 18), (40, 40, 40), -1)
                cv2.putText(
                    annotated_frame, pose_text, (x1 + 4, y2 + 13),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA
                )

                # Face box if available
                if s["face_bbox"]:
                    fx1, fy1, fx2, fy2 = s["face_bbox"]
                    cv2.rectangle(annotated_frame, (fx1, fy1), (fx2, fy2), (255, 230, 0), 1)

            # Draw visible phones
            for p in visible_phones:
                px1, py1, px2, py2 = p["bbox"]
                cv2.rectangle(annotated_frame, (px1, py1), (px2, py2), (0, 0, 255), 2)
                cv2.putText(
                    annotated_frame, f"Phone ({int(p['confidence']*100)}%)", (px1, max(12, py1 - 4)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 255), 1
                )

        return {
            "frame_idx": frame_idx,
            "timestamp": timestamp,
            "tracked_students": processed_students,
            "completed_events": newly_completed_events,
            "annotated_frame": annotated_frame
        }

    def finalize_session(self, final_timestamp: float) -> List[Dict[str, Any]]:
        """Flush and finalize any ongoing active events across all tracks."""
        return self.temporal_analyzer.finalize_all(final_timestamp)
