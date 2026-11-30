from typing import Dict, Any, List, Optional
from collections import defaultdict

class TemporalPatternAnalyzer:
    def __init__(self, debounce_seconds: float = 1.0):
        self.debounce_seconds = debounce_seconds
        
        # Current active state per track: track_id -> {activity_type, start_time, last_update, confidence, notes}
        self.active_activities: Dict[int, Dict[str, Any]] = {}
        
        # History of completed events per track: track_id -> list of event dicts
        self.completed_events: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
        
        # Aggregated statistics per track: track_id -> dict of durations and counts
        self.track_stats: Dict[int, Dict[str, Any]] = defaultdict(lambda: {
            "total_looking_forward_duration": 0.0,
            "total_looking_away_duration": 0.0,
            "total_downward_gaze_duration": 0.0,
            "downward_gaze_count": 0,
            "fatigue_events_count": 0,
            "phone_observations_count": 0,
            "concealed_phone_cues_count": 0,
            "expression_counts": defaultdict(int),
            "first_seen": None,
            "last_seen": None
        })

    def update_activity(
        self,
        track_id: int,
        student_id: Optional[int],
        activity_type: str,
        timestamp: float,
        confidence: float,
        event_status: str = "CONFIRMED",
        evidence_type: str = None,
        notes: str = None
    ) -> Optional[Dict[str, Any]]:
        """
        Updates ongoing activity for a track. If activity changes, finalizes previous activity
        and returns the completed event.
        """
        stats = self.track_stats[track_id]
        if stats["first_seen"] is None:
            stats["first_seen"] = timestamp
        stats["last_seen"] = timestamp

        completed_event = None
        current = self.active_activities.get(track_id)

        if current is not None:
            if current["activity_type"] == activity_type:
                # Same activity continues
                current["last_update"] = timestamp
                current["conf_sum"] += confidence
                current["conf_count"] += 1
            else:
                # Activity has changed! Finalize previous event
                duration = timestamp - current["start_time"]
                if duration >= 0.5: # Only record meaningful events (>= 0.5s)
                    avg_conf = round(current["conf_sum"] / max(1, current["conf_count"]), 3)
                    completed_event = {
                        "track_id": track_id,
                        "student_id": current["student_id"],
                        "activity_type": current["activity_type"],
                        "event_status": current["event_status"],
                        "start_time": round(current["start_time"], 2),
                        "end_time": round(timestamp, 2),
                        "duration": round(duration, 2),
                        "confidence_score": avg_conf,
                        "evidence_type": current.get("evidence_type"),
                        "notes": current.get("notes"),
                        "video_timestamp": round(current["start_time"], 2)
                    }
                    self.completed_events[track_id].append(completed_event)
                    self._update_stats_from_event(track_id, completed_event)

                # Start new activity
                self.active_activities[track_id] = {
                    "student_id": student_id,
                    "activity_type": activity_type,
                    "event_status": event_status,
                    "start_time": timestamp,
                    "last_update": timestamp,
                    "conf_sum": confidence,
                    "conf_count": 1,
                    "evidence_type": evidence_type,
                    "notes": notes
                }
        else:
            # First activity for this track
            self.active_activities[track_id] = {
                "student_id": student_id,
                "activity_type": activity_type,
                "event_status": event_status,
                "start_time": timestamp,
                "last_update": timestamp,
                "conf_sum": confidence,
                "conf_count": 1,
                "evidence_type": evidence_type,
                "notes": notes
            }

        return completed_event

    def finalize_track(self, track_id: int, final_timestamp: float) -> Optional[Dict[str, Any]]:
        """Finalizes any ongoing activity for a track when track ends or session stops."""
        current = self.active_activities.pop(track_id, None)
        if current is not None:
            duration = max(0.5, final_timestamp - current["start_time"])
            avg_conf = round(current["conf_sum"] / max(1, current["conf_count"]), 3)
            completed_event = {
                "track_id": track_id,
                "student_id": current["student_id"],
                "activity_type": current["activity_type"],
                "event_status": current["event_status"],
                "start_time": round(current["start_time"], 2),
                "end_time": round(final_timestamp, 2),
                "duration": round(duration, 2),
                "confidence_score": avg_conf,
                "evidence_type": current.get("evidence_type"),
                "notes": current.get("notes"),
                "video_timestamp": round(current["start_time"], 2)
            }
            self.completed_events[track_id].append(completed_event)
            self._update_stats_from_event(track_id, completed_event)
            return completed_event
        return None

    def finalize_all(self, final_timestamp: float) -> List[Dict[str, Any]]:
        """Finalizes all currently active activities for all tracks (e.g. at session end)."""
        final_events = []
        track_ids = list(self.active_activities.keys())
        for tid in track_ids:
            ev = self.finalize_track(tid, final_timestamp)
            if ev:
                final_events.append(ev)
        return final_events

    def _update_stats_from_event(self, track_id: int, event: Dict[str, Any]):
        stats = self.track_stats[track_id]
        act = event["activity_type"]
        dur = event["duration"]

        if act == "looking_forward":
            stats["total_looking_forward_duration"] += dur
        elif act in ["looking_away", "head_turned_away"]:
            stats["total_looking_away_duration"] += dur
        elif act == "downward_gaze":
            stats["total_downward_gaze_duration"] += dur
            stats["downward_gaze_count"] += 1
        elif "fatigue" in act or "sleeping" in act or "tiredness" in act:
            stats["fatigue_events_count"] += 1
        elif "phone" in act:
            if "concealed" in act:
                stats["concealed_phone_cues_count"] += 1
            else:
                stats["phone_observations_count"] += 1

    def get_track_summary(self, track_id: int) -> Dict[str, Any]:
        stats = self.track_stats[track_id]
        return {
            "total_looking_forward_duration": round(stats["total_looking_forward_duration"], 2),
            "total_looking_away_duration": round(stats["total_looking_away_duration"], 2),
            "total_downward_gaze_duration": round(stats["total_downward_gaze_duration"], 2),
            "downward_gaze_count": stats["downward_gaze_count"],
            "fatigue_events_count": stats["fatigue_events_count"],
            "phone_observations_count": stats["phone_observations_count"],
            "concealed_phone_cues_count": stats["concealed_phone_cues_count"],
            "expression_counts": dict(stats["expression_counts"]),
            "monitoring_duration": round((stats["last_seen"] or 0) - (stats["first_seen"] or 0), 2)
        }

