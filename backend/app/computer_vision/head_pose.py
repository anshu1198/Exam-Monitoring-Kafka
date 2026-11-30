import cv2
import numpy as np
from typing import Dict, Any, Optional

class HeadPoseEstimator:
    def __init__(self):
        # Canonical 3D facial landmarks
        self.model_points = np.array([
            [ 33.0, -25.0, -20.0],  # Right eye
            [-33.0, -25.0, -20.0],  # Left eye
            [  0.0,   0.0,   0.0],  # Nose tip
            [ 24.0,  35.0, -15.0],  # Right mouth corner
            [-24.0,  35.0, -15.0]   # Left mouth corner
        ], dtype=np.float64)

    def estimate_pose(self, landmarks: Dict[str, list], image_size: tuple) -> Dict[str, Any]:
        """
        landmarks: {'right_eye': [x,y], 'left_eye': [x,y], 'nose_tip': [x,y], 'right_mouth': [x,y], 'left_mouth': [x,y]}
        image_size: (w, h)
        """
        if not landmarks or "nose_tip" not in landmarks:
            return {
                "head_position": "Straight",
                "neck_position": "Straight",
                "pitch": 0.0,
                "yaw": 0.0,
                "roll": 0.0,
                "is_downward": False,
                "is_away": False,
                "is_dropped": False
            }

        re = np.array(landmarks["right_eye"])
        le = np.array(landmarks["left_eye"])
        nt = np.array(landmarks["nose_tip"])
        rm = np.array(landmarks["right_mouth"])
        lm = np.array(landmarks["left_mouth"])

        # Geometric calculation
        eye_dist = np.linalg.norm(re - le)
        if eye_dist < 4.0:
            return {
                "head_position": "Straight",
                "neck_position": "Straight",
                "pitch": 0.0,
                "yaw": 0.0,
                "roll": 0.0,
                "is_downward": False,
                "is_away": False,
                "is_dropped": False
            }

        eye_mid = (re + le) / 2.0
        mouth_mid = (rm + lm) / 2.0
        face_height = np.linalg.norm(eye_mid - mouth_mid)

        # Yaw: difference in distance between nose and both eyes
        dist_r_nose = np.linalg.norm(re - nt)
        dist_l_nose = np.linalg.norm(le - nt)
        yaw_ratio = (dist_l_nose - dist_r_nose) / (dist_l_nose + dist_r_nose + 1e-6)
        yaw_deg = float(np.clip(yaw_ratio * 70.0, -60.0, 60.0))

        # Pitch: vertical position of nose tip relative to eyes and mouth
        eye_to_nose_y = nt[1] - eye_mid[1]
        nose_to_mouth_y = mouth_mid[1] - nt[1]
        pitch_ratio = (eye_to_nose_y - nose_to_mouth_y) / (face_height + 1e-6)
        pitch_deg = float(np.clip(pitch_ratio * 45.0, -40.0, 50.0))

        # Roll: angle of the line connecting both eyes
        delta_y = le[1] - re[1]
        delta_x = le[0] - re[0]
        roll_deg = float(np.degrees(np.arctan2(delta_y, delta_x)))

        # Categorize Head Position
        is_dropped = pitch_deg > 22.0
        is_downward = pitch_deg > 13.0
        is_turned_left = yaw_deg < -15.0
        is_turned_right = yaw_deg > 15.0
        is_away = is_turned_left or is_turned_right

        if is_turned_left:
            head_pos = "Turned Left"
        elif is_turned_right:
            head_pos = "Turned Right"
        elif is_downward or is_dropped:
            head_pos = "Down"
        else:
            head_pos = "Straight"

        # Categorize Neck Position
        if abs(roll_deg) > 13.0:
            neck_pos = "Tilted"
        elif pitch_deg > 13.0:
            neck_pos = "Bent Forward"
        else:
            neck_pos = "Straight"

        return {
            "head_position": head_pos,
            "neck_position": neck_pos,
            "pitch": round(pitch_deg, 2),
            "yaw": round(yaw_deg, 2),
            "roll": round(roll_deg, 2),
            "is_downward": is_downward,
            "is_away": is_away,
            "is_dropped": is_dropped
        }
