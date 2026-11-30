import cv2
import numpy as np
from typing import Dict, Any, List, Optional

class LipAnalyzer:
    def __init__(self):
        # Buffer of recent mouth aspect ratios per track_id: track_id -> List[float]
        self.track_mar_history: Dict[int, List[float]] = {}
        # Consecutive wide-open mouth frames for yawn detection: track_id -> int
        self.yawn_consecutive: Dict[int, int] = {}

    def analyze_lips(
        self,
        landmarks: Dict[str, list],
        frame: Optional[np.ndarray] = None,
        face_crop: Optional[np.ndarray] = None,
        track_id: int = 0
    ) -> Dict[str, Any]:
        """
        Analyzes lip state, aperture ratio, and speech motion.
        Supports extraction directly from frame using global landmarks or local face_crop.
        Returns:
            {
                "lip_movement": str, # "Talking", "Silent", "Yawning", "NOT_OBSERVABLE"
                "is_talking": bool,
                "mouth_aspect_ratio": float,
                "confidence": float
            }
        """
        if not landmarks or "right_mouth" not in landmarks or "left_mouth" not in landmarks:
            return {
                "lip_movement": "NOT_OBSERVABLE",
                "is_talking": False,
                "mouth_aspect_ratio": 0.0,
                "confidence": 0.0
            }

        rm = np.array(landmarks["right_mouth"])
        lm = np.array(landmarks["left_mouth"])
        mouth_width = float(np.linalg.norm(rm - lm))
        if mouth_width < 4.0:
            return {
                "lip_movement": "NOT_OBSERVABLE",
                "is_talking": False,
                "mouth_aspect_ratio": 0.0,
                "confidence": 0.0
            }

        mar = 0.08 # baseline closed mouth
        extracted = False

        # 1. Prefer extraction directly from global frame using mouth landmarks
        if frame is not None and frame.size > 0:
            try:
                fh, fw = frame.shape[:2]
                mc_x = int((rm[0] + lm[0]) / 2.0)
                mc_y = int((rm[1] + lm[1]) / 2.0)
                
                box_y1 = max(0, int(mc_y - mouth_width * 0.35))
                box_y2 = min(fh, int(mc_y + mouth_width * 0.45))
                box_x1 = max(0, int(mc_x - mouth_width * 0.50))
                box_x2 = min(fw, int(mc_x + mouth_width * 0.50))
                
                if (box_y2 > box_y1 + 4) and (box_x2 > box_x1 + 4):
                    mouth_roi = frame[box_y1:box_y2, box_x1:box_x2]
                    mar = self._compute_mar(mouth_roi)
                    extracted = True
            except Exception:
                pass

        # 2. Fallback: extract mouth from lower 35% of face_crop
        if not extracted and face_crop is not None and face_crop.size > 0:
            try:
                ch, cw = face_crop.shape[:2]
                my1 = max(0, int(ch * 0.65))
                my2 = min(ch, int(ch * 0.95))
                mx1 = max(0, int(cw * 0.20))
                mx2 = min(cw, int(cw * 0.80))
                if (my2 > my1 + 4) and (mx2 > mx1 + 4):
                    mouth_roi = face_crop[my1:my2, mx1:mx2]
                    mar = self._compute_mar(mouth_roi)
                    extracted = True
            except Exception:
                pass

        # Update historical track buffer
        if track_id not in self.track_mar_history:
            self.track_mar_history[track_id] = []
        hist = self.track_mar_history[track_id]
        hist.append(mar)
        if len(hist) > 10:
            hist.pop(0)

        # Statistical analysis over recent frames
        mar_var = float(np.var(hist)) if len(hist) >= 3 else 0.0
        mar_avg = float(np.mean(hist)) if len(hist) > 0 else mar
        mar_range = float(np.max(hist) - np.min(hist)) if len(hist) >= 2 else 0.0

        # Yawn tracking: wide aperture for multiple consecutive frames (yawn lasts 1.5s+)
        yawn_frames = self.yawn_consecutive.get(track_id, 0)
        if mar > 0.62:
            yawn_frames += 1
        else:
            yawn_frames = 0
        self.yawn_consecutive[track_id] = yawn_frames

        # Speech classification
        is_talking = False
        if yawn_frames >= 6 or (mar > 0.68 and mar_avg > 0.55):
            status = "Yawning"
            is_talking = False
            conf = 0.92
        elif mar <= 0.12:
            # If current frame is closed
            if len(hist) >= 2 and hist[-2] <= 0.12:
                status = "Silent"
                is_talking = False
                conf = 0.90
            elif mar_avg > 0.18 and mar_var > 0.0015:
                # Brief closed frame during continuous speech modulation (e.g. consonants 'm', 'p')
                status = "Talking"
                is_talking = True
                conf = 0.82
            else:
                status = "Silent"
                is_talking = False
                conf = 0.88
        elif (mar > 0.18) or (mar_var > 0.0010 and mar_avg > 0.13) or (mar_range > 0.10 and mar_avg > 0.13):
            status = "Talking"
            is_talking = True
            conf = 0.88
        else:
            status = "Silent"
            is_talking = False
            conf = 0.85

        return {
            "lip_movement": status,
            "is_talking": is_talking,
            "mouth_aspect_ratio": round(mar, 3),
            "confidence": round(conf, 3)
        }

    def _compute_mar(self, mouth_roi: np.ndarray) -> float:
        """
        Computes mouth aperture ratio from mouth ROI.
        Analyzes oral cavity darkness and teeth contrast.
        """
        try:
            gray = cv2.cvtColor(mouth_roi, cv2.COLOR_BGR2GRAY) if len(mouth_roi.shape) == 3 else mouth_roi
            mh, mw = gray.shape[:2]
            if mh < 4 or mw < 4:
                return 0.08

            center_col = gray[:, int(mw * 0.25):int(mw * 0.75)]
            skin_val = float(np.median(gray[0:max(2, int(mh * 0.18)), :]))
            dark_thresh = skin_val * 0.65
            bright_thresh = min(250.0, max(skin_val * 1.28, 150.0))

            dark_pixels = np.count_nonzero(center_col < dark_thresh)
            teeth_pixels = np.count_nonzero(center_col > bright_thresh)
            aperture_ratio = float(dark_pixels + 0.6 * teeth_pixels) / float(center_col.size + 1e-5)

            vert_profile = np.mean(center_col, axis=1)
            opening_rows = np.count_nonzero((vert_profile < dark_thresh) | (vert_profile > bright_thresh))
            vert_opening_ratio = float(opening_rows) / float(max(1, mh))

            sob_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            y_energy = float(np.mean(np.abs(sob_y))) / 100.0

            mar = float(np.clip(aperture_ratio * 0.50 + vert_opening_ratio * 0.35 + y_energy * 0.10, 0.05, 0.95))
            return mar
        except Exception:
            return 0.08

