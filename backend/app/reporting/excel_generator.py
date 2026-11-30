import os
import pandas as pd
from typing import List, Dict, Any
from app.config import settings

class ExcelReportGenerator:
    @staticmethod
    def generate_session_excel(
        session_info: Dict[str, Any],
        student_summaries: List[Dict[str, Any]],
        event_logs: List[Dict[str, Any]],
        output_filename: str
    ) -> str:
        """
        Generates multi-tab Excel spreadsheet for session.
        """
        output_path = settings.REPORTS_DIR / output_filename
        
        with pd.ExcelWriter(str(output_path), engine='openpyxl') as writer:
            # Sheet 1: Session Overview
            df_overview = pd.DataFrame([session_info])
            df_overview.to_excel(writer, sheet_name='Session Overview', index=False)
            
            # Sheet 2: Student Summaries
            if student_summaries:
                df_students = pd.DataFrame(student_summaries)
            else:
                df_students = pd.DataFrame([{"Message": "No student records available"}])
            df_students.to_excel(writer, sheet_name='Student Activity Summary', index=False)
            
            # Sheet 3: Timestamped Event Logs
            if event_logs:
                df_events = pd.DataFrame(event_logs)
            else:
                df_events = pd.DataFrame([{"Message": "No events recorded"}])
            df_events.to_excel(writer, sheet_name='Detailed Activity Events', index=False)

        return str(output_path)

    @staticmethod
    def generate_student_excel(
        student_info: Dict[str, Any],
        stats: Dict[str, Any],
        event_logs: List[Dict[str, Any]],
        output_filename: str
    ) -> str:
        """
        Generates individual student activity analysis spreadsheet.
        """
        output_path = settings.REPORTS_DIR / output_filename
        with pd.ExcelWriter(str(output_path), engine='openpyxl') as writer:
            # Sheet 1: Student Profile & Key Metrics
            overview = {**student_info, **stats}
            df_overview = pd.DataFrame([overview])
            df_overview.to_excel(writer, sheet_name='Student Summary', index=False)

            # Sheet 2: Chronological Activity Events
            if event_logs:
                df_events = pd.DataFrame(event_logs)
            else:
                df_events = pd.DataFrame([{"Message": "No events recorded"}])
            df_events.to_excel(writer, sheet_name='Activity Timeline', index=False)

        return str(output_path)

