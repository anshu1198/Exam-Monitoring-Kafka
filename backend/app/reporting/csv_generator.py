import csv
from typing import List, Dict, Any
from app.config import settings

class CSVReportGenerator:
    @staticmethod
    def generate_events_csv(
        events: List[Dict[str, Any]],
        output_filename: str
    ) -> str:
        """
        Exports activity event records into CSV.
        """
        output_path = settings.REPORTS_DIR / output_filename
        fieldnames = [
            "event_id", "session_id", "track_id", "student_id", "student_name",
            "roll_number", "activity_type", "event_status", "start_time",
            "end_time", "duration", "confidence_score", "evidence_type", "notes"
        ]

        with open(output_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            for ev in events:
                writer.writerow(ev)

        return str(output_path)

