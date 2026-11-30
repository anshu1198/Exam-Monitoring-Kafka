import os
import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from ultralytics import YOLO
from app.config import settings

class PhoneDetector:
    def __init__(self, model_path: Optional[str] = None, conf_threshold: float = 0.28):
        self.conf_threshold = conf_threshold
        if model_path is None:
            model_path = str(settings.MODELS_DIR / "yolov8n.pt")
            
        self.model = YOLO(model_path)
        self.phone_class_id = 67 # COCO 'cell phone' class

    def detect_phones(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        return self._detect(frame)

    def detect(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """Polymorphic alias for detect_phones."""
        return self.detect_phones(frame)

    def _detect(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect visible mobile phones in the frame with high sensitivity.
        Returns list of bboxes: [{'bbox': [x1, y1, x2, y2], 'confidence': float}]
        """
        if frame is None or frame.size == 0:
            return []
            
        h, w = frame.shape[:2]

        # Resize to fast inference resolution
        scale_x = 1.0
        scale_y = 1.0
        infer_frame = frame
        if w > 480:
            target_w = 384
            target_h = int(h * (384.0 / w))
            infer_frame = cv2.resize(frame, (target_w, target_h))
            scale_x = w / float(target_w)
            scale_y = h / float(target_h)

        results = self.model(infer_frame, classes=[self.phone_class_id], conf=self.conf_threshold, verbose=False)
        
        phones = []
        for r in results:
            for box in r.boxes:
                xyxy = box.xyxy[0].cpu().numpy()
                conf = float(box.conf[0].cpu().numpy())
                
                # Scale coordinates back to original frame
                x1 = max(0, int(xyxy[0] * scale_x))
                y1 = max(0, int(xyxy[1] * scale_y))
                x2 = min(w, int(xyxy[2] * scale_x))
                y2 = min(h, int(xyxy[3] * scale_y))
                
                bw = x2 - x1
                bh = y2 - y1
                if bw < 12 or bh < 12:
                    continue
                
                phones.append({
                    "bbox": [x1, y1, x2, y2],
                    "confidence": round(conf, 4),
                    "label": "cell phone"
                })
        return phones

    def evaluate_student_phone_interaction(
        self,
        student_bbox: List[int],
        detected_phones: List[Dict[str, Any]],
        gaze_info: Dict[str, Any],
        head_pose: Dict[str, Any],
        downward_gaze_count: int = 0
    ) -> Dict[str, Any]:
        """
        Evaluates phone interaction or visible device pattern for a student.
        """
        if not student_bbox or len(student_bbox) != 4:
            if detected_phones:
                best = max(detected_phones, key=lambda p: p["confidence"])
                return {
                    "classification": "PHONE_VISIBLE",
                    "confidence": round(best["confidence"], 3),
                    "is_confirmed": True,
                    "notes": "Mobile phone visually detected in exam environment.",
                    "associated_phone_bbox": best["bbox"]
                }
            return {
                "classification": "NOT_OBSERVABLE",
                "confidence": 0.0,
                "is_confirmed": False,
                "notes": "Student body area not observable.",
                "associated_phone_bbox": None
            }

        # If any phone is detected in the video frame, flag it immediately
        if detected_phones:
            best_phone = max(detected_phones, key=lambda p: p["confidence"])
            max_phone_conf = best_phone["confidence"]
            is_looking_down_or_at_phone = (
                gaze_info.get("is_downward", False) or
                head_pose.get("is_downward", False) or
                head_pose.get("head_position") == "Down"
            )
            if is_looking_down_or_at_phone:
                return {
                    "classification": "POSSIBLE_PHONE_INTERACTION",
                    "confidence": round(min(0.98, max_phone_conf + 0.15), 3),
                    "is_confirmed": True,
                    "notes": "Visible mobile phone detected with downward gaze interaction.",
                    "associated_phone_bbox": best_phone["bbox"]
                }
            else:
                return {
                    "classification": "PHONE_VISIBLE",
                    "confidence": round(max_phone_conf, 3),
                    "is_confirmed": True,
                    "notes": "Mobile phone visually detected in candidate workspace.",
                    "associated_phone_bbox": best_phone["bbox"]
                }

        # Case 2: Hidden / Concealed Device Heuristic
        is_downward = gaze_info.get("is_downward", False) or head_pose.get("head_position") == "Down"
        if (downward_gaze_count >= settings.CONCEALED_PHONE_COUNT_THRESHOLD and is_downward):
            return {
                "classification": "POSSIBLE_CONCEALED_DEVICE_INTERACTION",
                "confidence": 0.65,
                "is_confirmed": False,
                "notes": f"Observed repeated downward gaze ({downward_gaze_count} times). Device not visible; unconfirmed.",
                "associated_phone_bbox": None
            }

        return {
            "classification": "NOT_CONFIRMED",
            "confidence": 0.0,
            "is_confirmed": False,
            "notes": "No phone detected.",
            "associated_phone_bbox": None
        }
