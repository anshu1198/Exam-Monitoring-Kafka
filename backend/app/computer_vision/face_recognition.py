import os
import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from app.config import settings

class FaceRecognizer:
    def __init__(self, model_path: Optional[str] = None, match_threshold: float = 0.50):
        if model_path is None:
            model_path = str(settings.MODELS_DIR / "face_recognition_sface_2021dec.onnx")
        
        self.model_path = model_path
        self.match_threshold = match_threshold
        self.recognizer = None
        
        if os.path.exists(model_path):
            self.recognizer = cv2.FaceRecognizerSF.create(self.model_path, "")

    def extract_embedding(self, frame: np.ndarray, raw_face: np.ndarray) -> Optional[np.ndarray]:
        """
        Aligns the face and extracts a 128-D normalized embedding.
        raw_face is the 15-element array from YuNet.
        """
        if self.recognizer is None or frame is None or raw_face is None:
            return None
            
        try:
            aligned_face = self.recognizer.alignCrop(frame, raw_face)
            feature = self.recognizer.feature(aligned_face) # Shape: (1, 128)
            # Normalize feature vector
            norm = np.linalg.norm(feature)
            if norm > 0:
                feature = feature / norm
            return feature.flatten()
        except Exception as e:
            print(f"Face embedding extraction error: {e}")
            return None

    def match_face(
        self,
        query_embedding: np.ndarray,
        enrolled_students: List[Dict[str, Any]]
    ) -> Tuple[Optional[int], str, float, bool]:
        """
        Compares query_embedding with all enrolled students.
        enrolled_students: list of dicts:
            {'student_id': int, 'name': str, 'roll_number': str, 'embedding': np.ndarray}
        Returns:
            (student_id, name_or_unknown, confidence_score, is_recognized)
        """
        if query_embedding is None or len(enrolled_students) == 0:
            return None, "UNKNOWN", 0.0, False

        q_feat = np.array(query_embedding, dtype=np.float32).reshape(1, -1)
        q_norm = np.linalg.norm(q_feat)
        if q_norm > 0:
            q_feat = q_feat / q_norm

        best_score = -1.0
        best_student = None

        for student in enrolled_students:
            s_feat = np.array(student["embedding"], dtype=np.float32).reshape(1, -1)
            s_norm = np.linalg.norm(s_feat)
            if s_norm > 0:
                s_feat = s_feat / s_norm
                
            # Cosine similarity
            cosine_sim = float(np.dot(q_feat, s_feat.T)[0][0])
            if cosine_sim > best_score:
                best_score = cosine_sim
                best_student = student

        # Check threshold
        if best_score >= self.match_threshold and best_student is not None:
            confidence = min(0.99, max(0.50, (best_score + 1.0) / 2.0))
            return best_student["student_id"], best_student["name"], round(confidence, 4), True
        else:
            conf = max(0.0, round((best_score + 1.0) / 2.0, 4)) if best_score > -1.0 else 0.0
            return None, "UNKNOWN", conf, False

