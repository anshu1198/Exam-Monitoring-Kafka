import os
import cv2
import numpy as np
from typing import List, Dict, Any
from ultralytics import YOLO
from app.config import settings

class PersonDetector:
    def __init__(self, model_path: str = None, conf_threshold: float = None):
        self.conf_threshold = conf_threshold or settings.PERSON_DETECTION_CONFIDENCE
        if model_path is None:
            model_path = str(settings.MODELS_DIR / "yolov8n.pt")
        
        self.model = YOLO(model_path)
        # Warmup or check class names
        self.person_class_id = 0 # COCO person class

    def detect(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect persons in the given BGR frame.
        Returns list of dicts with 'bbox': [x1, y1, x2, y2] and 'confidence': float
        """
        if frame is None or frame.size == 0:
            return []
        
        h, w = frame.shape[:2]
        results = self.model(frame, classes=[self.person_class_id], conf=self.conf_threshold, verbose=False)
        
        detections = []
        for r in results:
            boxes = r.boxes
            for box in boxes:
                xyxy = box.xyxy[0].cpu().numpy()
                conf = float(box.conf[0].cpu().numpy())
                
                x1 = max(0, int(xyxy[0]))
                y1 = max(0, int(xyxy[1]))
                x2 = min(w, int(xyxy[2]))
                y2 = min(h, int(xyxy[3]))
                
                # Check for reasonable minimum size for person detection
                if (x2 - x1) > 20 and (y2 - y1) > 30:
                    detections.append({
                        "bbox": [x1, y1, x2, y2],
                        "confidence": round(conf, 4),
                        "label": "person"
                    })
                    
        return detections

