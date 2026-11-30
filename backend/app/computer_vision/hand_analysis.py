import cv2
import numpy as np
from typing import Dict, Any, List

class HandAnalyzer:
    def __init__(self):
        pass

    def analyze_hand_lap_movement(
        self,
        person_bbox: List[int],
        prev_lower_body_crop: np.ndarray,
        curr_frame: np.ndarray
    ) -> Dict[str, Any]:
        """
        Analyzes motion in the lap / lower desk level of the student bounding box.
        """
        if person_bbox is None or len(person_bbox) != 4 or curr_frame is None:
            return {"hand_movement_detected": False, "motion_magnitude": 0.0, "crop": None}

        x1, y1, x2, y2 = person_bbox
        h = y2 - y1
        w = x2 - x1
        
        # Lower region (lap / desk height) is roughly the bottom 40% of the bounding box
        lap_y1 = max(0, int(y1 + 0.6 * h))
        lap_y2 = min(curr_frame.shape[0], y2)
        lap_x1 = max(0, int(x1 + 0.2 * w))
        lap_x2 = min(curr_frame.shape[1], int(x2 - 0.2 * w))

        if lap_y2 <= lap_y1 or lap_x2 <= lap_x1:
            return {"hand_movement_detected": False, "motion_magnitude": 0.0, "crop": None}

        current_crop = curr_frame[lap_y1:lap_y2, lap_x1:lap_x2]
        gray_curr = cv2.cvtColor(current_crop, cv2.COLOR_BGR2GRAY) if len(current_crop.shape) == 3 else current_crop

        if prev_lower_body_crop is None or prev_lower_body_crop.shape != gray_curr.shape:
            return {"hand_movement_detected": False, "motion_magnitude": 0.0, "crop": gray_curr}

        diff = cv2.absdiff(prev_lower_body_crop, gray_curr)
        mean_diff = float(np.mean(diff))

        # If motion is moderate (hand typing or moving, not whole body sudden shift)
        has_motion = 4.0 <= mean_diff <= 35.0

        return {
            "hand_movement_detected": has_motion,
            "motion_magnitude": round(mean_diff, 2),
            "crop": gray_curr
        }

