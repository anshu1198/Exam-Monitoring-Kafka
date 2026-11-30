from typing import Dict, Any, List, Optional
from app.config import settings

class FatigueDetector:
    def __init__(self):
        # Buffer structure: track_id -> dict of timestamps & consecutive counts
        self.track_buffers: Dict[int, Dict[str, Any]] = {}

    def update_and_detect(
        self,
        track_id: int,
        timestamp: float,
        eye_status: str, # "open", "closed"
        head_pose: Dict[str, Any],
        lip_info: Dict[str, Any],
        fatigue_threshold_seconds: float = 2.0
    ) -> Dict[str, Any]:
        """
        Updates temporal fatigue cues for a student track, counts blinks, and identifies drowsiness.
        Returns:
            {
                "event": Optional[Dict[str, Any]], # fatigue event if triggered
                "blink_count": int,
                "is_drowsy": bool,
                "closed_duration": float,
                "fatigue_status": str # "normal", "drowsy", "sleeping"
            }
        """
        if track_id not in self.track_buffers:
            self.track_buffers[track_id] = {
                "eye_closed_start": None,
                "last_eye_closed_time": None,
                "closed_duration": 0.0,
                "prev_eye_status": "open",
                "blink_count": 0,
                "head_drop_start": None,
                "head_drop_duration": 0.0,
                "yawn_count": 0,
                "last_yawn_time": 0.0,
                "cue_history": []
            }

        buf = self.track_buffers[track_id]
        prev_status = buf["prev_eye_status"]
        is_eye_closed = (eye_status.lower() == "closed")

        # 1. Blink Counting State Machine
        # Blink = closed for a short time (0.05s to 0.85s) and then opened
        if is_eye_closed:
            if buf["eye_closed_start"] is None:
                buf["eye_closed_start"] = timestamp
            buf["last_eye_closed_time"] = timestamp
            buf["closed_duration"] = timestamp - buf["eye_closed_start"]
        else:
            # Transition from closed to open
            if prev_status == "closed" and buf["eye_closed_start"] is not None:
                closure_time = timestamp - buf["eye_closed_start"]
                if 0.05 <= closure_time <= 0.85:
                    buf["blink_count"] += 1
            
            # Reset closed start once eyes are open for > 0.25s
            if buf["last_eye_closed_time"] is not None and (timestamp - buf["last_eye_closed_time"]) > 0.25:
                buf["eye_closed_start"] = None
                buf["closed_duration"] = 0.0

        buf["prev_eye_status"] = eye_status.lower()

        # 2. Head Dropping Tracking
        is_dropped = head_pose.get("is_dropped", False) or head_pose.get("head_position") == "Down"
        if is_dropped:
            if buf["head_drop_start"] is None:
                buf["head_drop_start"] = timestamp
            buf["head_drop_duration"] = timestamp - buf["head_drop_start"]
        else:
            if buf["head_drop_start"] is not None and (timestamp - buf.get("last_head_drop_time", timestamp)) > 1.0:
                buf["head_drop_start"] = None
                buf["head_drop_duration"] = 0.0
            buf["last_head_drop_time"] = timestamp

        # 3. Yawning Tracking
        is_yawning = (lip_info.get("lip_movement") in ["Yawning", "yawning_like"])
        if is_yawning and (timestamp - buf["last_yawn_time"]) > 3.0:
            buf["yawn_count"] += 1
            buf["last_yawn_time"] = timestamp

        # 4. Multi-cue temporal evaluation
        evidence = []
        is_drowsy = False
        fatigue_status = "normal"
        fatigue_event = None

        if buf["closed_duration"] >= fatigue_threshold_seconds:
            evidence.append("prolonged_eye_closure")
            is_drowsy = True
            fatigue_status = "drowsy"
        if buf["head_drop_duration"] >= 2.5:
            evidence.append("head_dropping")
        if buf["yawn_count"] > 0 and (timestamp - buf["last_yawn_time"]) < 25.0:
            evidence.append("yawning_movement")

        # Classify Sleeping vs Drowsy
        if buf["closed_duration"] >= (fatigue_threshold_seconds + 1.5) or (buf["closed_duration"] >= fatigue_threshold_seconds and buf["head_drop_duration"] >= 2.0):
            fatigue_status = "sleeping"
            is_drowsy = True
            fatigue_event = {
                "fatigue_type": "POSSIBLE_SLEEPING",
                "start_time": round(buf["eye_closed_start"] or timestamp, 2),
                "end_time": round(timestamp, 2),
                "duration": round(buf["closed_duration"], 2),
                "confidence": 0.90,
                "evidence_cues": evidence or ["prolonged_eye_closure"]
            }
        elif is_drowsy or len(evidence) >= 2:
            fatigue_status = "drowsy"
            is_drowsy = True
            fatigue_event = {
                "fatigue_type": "POSSIBLE_TIREDNESS",
                "start_time": round(buf["eye_closed_start"] or timestamp, 2),
                "end_time": round(timestamp, 2),
                "duration": round(buf["closed_duration"], 2),
                "confidence": 0.82,
                "evidence_cues": evidence or ["drowsiness_detected"]
            }

        res = {
            "event": fatigue_event,
            "blink_count": buf["blink_count"],
            "is_drowsy": is_drowsy,
            "closed_duration": round(buf["closed_duration"], 2),
            "duration": round(buf["closed_duration"], 2),
            "fatigue_status": fatigue_status
        }
        if fatigue_event:
            res["fatigue_type"] = fatigue_event["fatigue_type"]
        return res
