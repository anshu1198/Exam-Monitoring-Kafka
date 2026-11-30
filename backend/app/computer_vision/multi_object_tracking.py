import numpy as np
from typing import List, Dict, Any, Tuple
from scipy.optimize import linear_sum_assignment

class KalmanBoxTracker:
    count = 0

    def __init__(self, bbox: List[float]):
        """
        bbox is [x1, y1, x2, y2]
        State vector: [x_center, y_center, s (area), r (aspect ratio), vx, vy, vs]
        """
        KalmanBoxTracker.count += 1
        self.id = KalmanBoxTracker.count
        
        # [x1, y1, x2, y2]
        self.bbox = np.array(bbox, dtype=float)
        w = max(1.0, bbox[2] - bbox[0])
        h = max(1.0, bbox[3] - bbox[1])
        x_center = bbox[0] + w / 2.0
        y_center = bbox[1] + h / 2.0
        s = w * h
        r = w / float(h)
        
        self.x = np.array([x_center, y_center, s, r, 0.0, 0.0, 0.0])
        self.time_since_update = 0
        self.hits = 1
        self.hit_streak = 1
        self.age = 0
        self.history = []
        
        # Enrolled student ID mapped to this tracker
        self.matched_student_id = None
        self.recognition_confidence = 0.0
        self.recognition_counts = {} # student_id -> count of positive matches

    def update(self, bbox: List[float]):
        self.time_since_update = 0
        self.hits += 1
        self.hit_streak += 1
        self.bbox = np.array(bbox, dtype=float)
        
        w = max(1.0, bbox[2] - bbox[0])
        h = max(1.0, bbox[3] - bbox[1])
        x_center = bbox[0] + w / 2.0
        y_center = bbox[1] + h / 2.0
        s = w * h
        r = w / float(h)
        
        # Smooth state update
        alpha = 0.7
        self.x[0] = alpha * x_center + (1 - alpha) * self.x[0]
        self.x[1] = alpha * y_center + (1 - alpha) * self.x[1]
        self.x[2] = alpha * s + (1 - alpha) * self.x[2]
        self.x[3] = alpha * r + (1 - alpha) * self.x[3]

    def predict(self) -> List[float]:
        self.age += 1
        if self.time_since_update > 0:
            self.hit_streak = 0
        self.time_since_update += 1
        return self.get_state()

    def get_state(self) -> List[float]:
        w = np.sqrt(max(1.0, self.x[2] * self.x[3]))
        h = max(1.0, self.x[2] / max(1e-6, w))
        x1 = self.x[0] - w / 2.0
        y1 = self.x[1] - h / 2.0
        x2 = self.x[0] + w / 2.0
        y2 = self.x[1] + h / 2.0
        return [float(x1), float(y1), float(x2), float(y2)]


def iou_batch(bb_test: np.ndarray, bb_gt: np.ndarray) -> np.ndarray:
    """
    Computes IOU between two sets of bboxes:
    bb_test: N x 4 [x1, y1, x2, y2]
    bb_gt: M x 4 [x1, y1, x2, y2]
    """
    if bb_test.size == 0 or bb_gt.size == 0:
        return np.zeros((bb_test.shape[0], bb_gt.shape[0]))
    
    bb_gt = np.expand_dims(bb_gt, 0)
    bb_test = np.expand_dims(bb_test, 1)

    xx1 = np.maximum(bb_test[..., 0], bb_gt[..., 0])
    yy1 = np.maximum(bb_test[..., 1], bb_gt[..., 1])
    xx2 = np.minimum(bb_test[..., 2], bb_gt[..., 2])
    yy2 = np.minimum(bb_test[..., 3], bb_gt[..., 3])
    w = np.maximum(0.0, xx2 - xx1)
    h = np.maximum(0.0, yy2 - yy1)
    wh = w * h
    o = wh / (
        (bb_test[..., 2] - bb_test[..., 0]) * (bb_test[..., 3] - bb_test[..., 1])
        + (bb_gt[..., 2] - bb_gt[..., 0]) * (bb_gt[..., 3] - bb_gt[..., 1])
        - wh
    )
    return o


class MultiObjectTracker:
    def __init__(self, max_age: int = 30, min_hits: int = 1, iou_threshold: float = 0.25):
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.trackers: List[KalmanBoxTracker] = []
        self.frame_count = 0

    def update(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        detections is list of dicts with 'bbox': [x1, y1, x2, y2], 'confidence': float
        Returns list of tracked objects with 'track_id', 'bbox', 'matched_student_id'
        """
        self.frame_count += 1
        
        # Predict positions of existing trackers
        trks = np.zeros((len(self.trackers), 4))
        to_del = []
        for t, trk in enumerate(self.trackers):
            pos = trk.predict()
            trks[t, :] = pos
            if np.any(np.isnan(pos)):
                to_del.append(t)
        
        for t in reversed(to_del):
            self.trackers.pop(t)
            
        trks = np.delete(trks, to_del, axis=0)

        dets = np.array([d['bbox'] for d in detections]) if len(detections) > 0 else np.empty((0, 4))
        
        # Associate detections to trackers
        matched, unmatched_dets, unmatched_trks = self._associate(dets, trks)

        # Update matched trackers
        for m in matched:
            det_idx, trk_idx = m[0], m[1]
            self.trackers[trk_idx].update(dets[det_idx])

        # Create new trackers for unmatched detections
        for i in unmatched_dets:
            trk = KalmanBoxTracker(dets[i])
            self.trackers.append(trk)

        # Remove dead trackers
        ret = []
        i = len(self.trackers)
        for trk in reversed(self.trackers):
            i -= 1
            d = trk.get_state()
            if trk.time_since_update < 1 and (trk.hit_streak >= self.min_hits or self.frame_count <= self.min_hits):
                ret.append({
                    'track_id': trk.id,
                    'bbox': [max(0, int(d[0])), max(0, int(d[1])), max(0, int(d[2])), max(0, int(d[3]))],
                    'matched_student_id': trk.matched_student_id,
                    'recognition_confidence': trk.recognition_confidence,
                    'hits': trk.hits,
                    'age': trk.age
                })
            if trk.time_since_update > self.max_age:
                self.trackers.pop(i)

        return ret

    def set_identity(self, track_id: int, student_id: int, confidence: float):
        """Associate or strengthen identity association for a track ID."""
        for trk in self.trackers:
            if trk.id == track_id:
                trk.recognition_counts[student_id] = trk.recognition_counts.get(student_id, 0) + 1
                # When recognized with high confidence multiple times, bind permanently
                if trk.recognition_counts[student_id] >= 2 and confidence >= trk.recognition_confidence:
                    trk.matched_student_id = student_id
                    trk.recognition_confidence = confidence

    def _associate(self, detections: np.ndarray, trackers: np.ndarray):
        if len(trackers) == 0:
            return np.empty((0, 2), dtype=int), tuple(range(len(detections))), tuple()
        if len(detections) == 0:
            return np.empty((0, 2), dtype=int), tuple(), tuple(range(len(trackers)))

        iou_matrix = iou_batch(detections, trackers)
        if min(iou_matrix.shape) > 0:
            a = (iou_matrix > self.iou_threshold).astype(np.int32)
            if a.sum(1).max() == 1 and a.sum(0).max() == 1:
                matched_indices = np.stack(np.where(a), axis=1)
            else:
                row_ind, col_ind = linear_sum_assignment(-iou_matrix)
                matched_indices = np.stack((row_ind, col_ind), axis=1)
        else:
            matched_indices = np.empty((0, 2), dtype=int)

        unmatched_detections = []
        for d, det in enumerate(detections):
            if d not in matched_indices[:, 0]:
                unmatched_detections.append(d)
        unmatched_trackers = []
        for t, trk in enumerate(trackers):
            if t not in matched_indices[:, 1]:
                unmatched_trackers.append(t)

        # Filter out matches with low IOU
        matches = []
        for m in matched_indices:
            if iou_matrix[m[0], m[1]] < self.iou_threshold:
                unmatched_detections.append(m[0])
                unmatched_trackers.append(m[1])
            else:
                matches.append(m.reshape(1, 2))
                
        if len(matches) == 0:
            matches = np.empty((0, 2), dtype=int)
        else:
            matches = np.concatenate(matches, axis=0)

        return matches, np.array(unmatched_detections), np.array(unmatched_trackers)

