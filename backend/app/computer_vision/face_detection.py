import os
import cv2
import numpy as np
from typing import List, Dict, Any, Optional
from app.config import settings

class FaceDetector:
    def __init__(self, model_path: Optional[str] = None, score_threshold: float = 0.40):
        if model_path is None:
            model_path = str(settings.MODELS_DIR / "face_detection_yunet_2023mar.onnx")
        
        self.model_path = model_path
        self.score_threshold = score_threshold
        self.detector = None
        self.current_input_size = (320, 320)
        
        if os.path.exists(model_path):
            self.detector = cv2.FaceDetectorYN.create(
                model=self.model_path,
                config="",
                input_size=self.current_input_size,
                score_threshold=self.score_threshold,
                nms_threshold=0.3,
                top_k=500
            )

    def detect(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detects faces in frame.
        Returns list of dicts:
        {
            'bbox': [x1, y1, x2, y2],
            'confidence': float,
            'landmarks': {
                'right_eye': [x, y],
                'left_eye': [x, y],
                'nose_tip': [x, y],
                'right_mouth': [x, y],
                'left_mouth': [x, y]
            },
            'raw_face': ndarray (15 elements for SFace input)
        }
        """
        if frame is None or frame.size == 0 or self.detector is None:
            return []
            
        h, w = frame.shape[:2]
        if self.current_input_size != (w, h):
            self.detector.setInputSize((w, h))
            self.current_input_size = (w, h)
            
        _, faces = self.detector.detect(frame)
        
        results = []
        if faces is not None:
            for face in faces:
                x, y, fw, fh = int(face[0]), int(face[1]), int(face[2]), int(face[3])
                score = float(face[-1])
                
                x1 = max(0, x)
                y1 = max(0, y)
                x2 = min(w, x + fw)
                y2 = min(h, y + fh)
                
                if (x2 - x1) < 15 or (y2 - y1) < 15:
                    continue
                    
                landmarks = {
                    "right_eye": [float(face[4]), float(face[5])],
                    "left_eye": [float(face[6]), float(face[7])],
                    "nose_tip": [float(face[8]), float(face[9])],
                    "right_mouth": [float(face[10]), float(face[11])],
                    "left_mouth": [float(face[12]), float(face[13])]
                }
                
                results.append({
                    "bbox": [x1, y1, x2, y2],
                    "confidence": round(score, 4),
                    "landmarks": landmarks,
                    "raw_face": face
                })
                
        return results

