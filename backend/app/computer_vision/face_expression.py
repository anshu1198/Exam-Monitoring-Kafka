import os
import cv2
import numpy as np
from typing import Dict, Any, Optional
from app.config import settings

class FacialExpressionClassifier:
    def __init__(self, model_path: Optional[str] = None):
        if model_path is None:
            model_path = str(settings.MODELS_DIR / "facial_expression_fer.onnx")
            
        self.model_path = model_path
        self.net = None
        
        # FERPlus original classes:
        # 0: neutral, 1: happiness, 2: surprise, 3: sadness, 4: anger, 5: disgust, 6: fear, 7: contempt
        self.base_emotions = [
            "neutral", "happy", "surprised", "sad",
            "angry", "disgust", "fearful", "contempt"
        ]
        
        if os.path.exists(model_path):
            try:
                self.net = cv2.dnn.readNetFromONNX(self.model_path)
            except Exception as e:
                print(f"Error loading FER ONNX model: {e}")

    def classify(self, face_img: np.ndarray, head_pitch: float = 0.0, eye_openness: float = 1.0) -> Dict[str, Any]:
        """
        Classifies visible facial expression.
        Returns:
            {
                "expression": str,
                "confidence": float,
                "description": str,
                "is_observable": bool
            }
        """
        if face_img is None or face_img.size == 0 or self.net is None:
            return {
                "expression": "NOT_OBSERVABLE",
                "confidence": 0.0,
                "description": "Face is not observable or clear enough for expression analysis.",
                "is_observable": False
            }
            
        h, w = face_img.shape[:2]
        if h < 25 or w < 25:
            return {
                "expression": "NOT_OBSERVABLE",
                "confidence": 0.0,
                "description": "Face resolution is insufficient for expression analysis.",
                "is_observable": False
            }

        try:
            if len(face_img.shape) == 3:
                gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
            else:
                gray = face_img

            resized = cv2.resize(gray, (64, 64))
            blob = resized.astype(np.float32)
            # FER+ expects shape (1, 1, 64, 64)
            blob = np.expand_dims(blob, axis=(0, 1))

            self.net.setInput(blob)
            preds = self.net.forward()[0]
            
            # Softmax
            exp_preds = np.exp(preds - np.max(preds))
            probs = exp_preds / np.sum(exp_preds)
            
            top_idx = int(np.argmax(probs))
            top_prob = float(probs[top_idx])
            raw_emotion = self.base_emotions[top_idx]

            # Contextual refinement for classroom behaviors:
            # If contempt/neutral with downward head tilt or lowered eyelids -> Bored-looking expression
            # If mixture of surprise and sadness/confusion -> Confused-like expression
            final_expression = raw_emotion.capitalize()
            
            if (raw_emotion in ["neutral", "contempt", "sad"] and eye_openness < 0.6 and head_pitch > 10.0):
                final_expression = "Bored-looking"
                description = "Bored-looking expression pattern observed."
                confidence = round(min(0.95, top_prob + 0.1), 4)
            elif (raw_emotion in ["surprise", "fearful"] and probs[3] > 0.15) or (raw_emotion == "neutral" and probs[2] > 0.20 and probs[3] > 0.20):
                final_expression = "Confused-like"
                description = "Confused-like facial expression observed."
                confidence = round(min(0.92, (probs[2] + probs[3] + top_prob) / 2.0), 4)
            else:
                description = f"Visual {final_expression.lower()} expression observed."
                confidence = round(top_prob, 4)

            return {
                "expression": final_expression,
                "confidence": confidence,
                "description": description,
                "is_observable": True,
                "probabilities": {self.base_emotions[i].capitalize(): round(float(probs[i]), 3) for i in range(len(self.base_emotions))}
            }
        except Exception as e:
            return {
                "expression": "NOT_OBSERVABLE",
                "confidence": 0.0,
                "description": f"Analysis failed: {str(e)}",
                "is_observable": False
            }

