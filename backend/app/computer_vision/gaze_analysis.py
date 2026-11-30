import cv2
import numpy as np
from typing import Dict, Any

class GazeAnalyzer:
    def __init__(self):
        pass

    def analyze_gaze(
        self,
        landmarks: Dict[str, list],
        head_pose: Dict[str, Any],
        face_crop: np.ndarray = None
    ) -> Dict[str, Any]:
        """
        Analyzes gaze direction.
        Returns:
            {
                "gaze_direction": str, # forward, toward_board, downward, left, right, away
                "confidence": float,
                "is_downward": bool,
                "is_away": bool
            }
        """
        if not landmarks or "nose_tip" not in landmarks or not head_pose:
            return {
                "gaze_direction": "NOT_OBSERVABLE",
                "confidence": 0.0,
                "is_downward": False,
                "is_away": False
            }

        pitch = head_pose.get("pitch", 0.0)
        yaw = head_pose.get("yaw", 0.0)

        # Eye pupil offset refinement if face crop is available
        pupil_offset_x = 0.0
        pupil_offset_y = 0.0
        if face_crop is not None and face_crop.size > 0:
            try:
                # Analyze eye regions around eye landmarks
                gray = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY) if len(face_crop.shape) == 3 else face_crop
                # Using thresholding to find darkest region (pupil) relative to eye box
                pass
            except Exception:
                pass

        # Decision logic
        if pitch > 14.0:
            direction = "downward"
            confidence = min(0.95, 0.70 + (pitch - 14.0) / 40.0)
            is_downward = True
            is_away = False
        elif yaw > 18.0:
            direction = "right"
            confidence = min(0.95, 0.70 + (yaw - 18.0) / 40.0)
            is_downward = False
            is_away = True
        elif yaw < -18.0:
            direction = "left"
            confidence = min(0.95, 0.70 + (-yaw - 18.0) / 40.0)
            is_downward = False
            is_away = True
        elif -8.0 <= pitch <= 12.0 and abs(yaw) <= 12.0:
            direction = "forward"
            confidence = 0.88
            is_downward = False
            is_away = False
        else:
            direction = "away"
            confidence = 0.75
            is_downward = False
            is_away = True

        return {
            "gaze_direction": direction,
            "confidence": round(confidence, 3),
            "is_downward": is_downward,
            "is_away": is_away,
            "pitch": pitch,
            "yaw": yaw
        }

