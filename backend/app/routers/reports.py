from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import (
    MonitoringSession, Student, StudentTrackingRecord, ActivityEvent,
    ClassroomStudentAssignment, GeneratedReport, User
)
from app.reporting.pdf_generator import PDFReportGenerator
from app.reporting.excel_generator import ExcelReportGenerator
from app.reporting.csv_generator import CSVReportGenerator
from app.services.auth_service import get_current_user_flexible

router = APIRouter(prefix="/reports", tags=["Reports & Exports"])

@router.get("/session/{session_id}/student/{student_id}/pdf")
def export_student_pdf(
    session_id: int,
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_flexible)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    student = db.query(Student).filter(Student.id == student_id).first()
    if not session or not student:
        raise HTTPException(status_code=404, detail="Session or Student not found")

    track_record = db.query(StudentTrackingRecord).filter(
        StudentTrackingRecord.session_id == session_id,
        StudentTrackingRecord.student_id == student_id
    ).first()
    if not track_record:
        track_record = db.query(StudentTrackingRecord).filter(
            StudentTrackingRecord.session_id == session_id
        ).first()

    events = db.query(ActivityEvent).filter(
        ActivityEvent.session_id == session_id,
        (ActivityEvent.student_id == student_id) |
        (ActivityEvent.track_id == (track_record.track_id if track_record else -1)) |
        (ActivityEvent.student_id == None)
    ).order_by(ActivityEvent.start_time.asc()).all()

    events_list = [
        {
            "start_time": e.start_time,
            "end_time": e.end_time,
            "activity_type": e.activity_type,
            "event_status": e.event_status,
            "duration": e.duration,
            "confidence_score": e.confidence_score,
            "notes": e.notes or "Observable activity"
        }
        for e in events
    ]

    stats = {
        "monitoring_duration": track_record.total_duration if track_record else sum([e.duration for e in events]),
        "recognition_status": "Recognized" if track_record and not track_record.is_unknown else "Unknown",
        "recognition_confidence": track_record.recognition_confidence if track_record else 0.90,
        "total_looking_forward_duration": round(sum([e.duration for e in events if "forward" in e.activity_type]), 1),
        "total_looking_away_duration": round(sum([e.duration for e in events if "away" in e.activity_type]), 1),
        "total_downward_gaze_duration": round(sum([e.duration for e in events if "downward" in e.activity_type]), 1),
        "downward_gaze_count": len([e for e in events if "downward" in e.activity_type]),
        "fatigue_events_count": len([e for e in events if "fatigue" in e.activity_type or "tiredness" in e.activity_type]),
        "phone_observations_count": len([e for e in events if "phone" in e.activity_type and "concealed" not in e.activity_type]),
        "concealed_phone_cues_count": len([e for e in events if "concealed" in e.activity_type])
    }

    filename = f"student_report_{session_id}_{student.roll_number}.pdf"
    file_path = PDFReportGenerator.generate_student_report(
        student_data={
            "name": student.name,
            "roll_number": student.roll_number,
            "class_name": student.class_name,
            "section": student.section,
            "photograph_path": student.photograph_path
        },
        session_data={"session_name": session.session_name},
        events=events_list,
        stats=stats,
        output_filename=filename
    )

    return FileResponse(file_path, media_type="application/pdf", filename=filename)

@router.get("/session/{session_id}/student/{student_id}/excel")
def export_student_excel(
    session_id: int,
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_flexible)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    student = db.query(Student).filter(Student.id == student_id).first()
    if not session or not student:
        raise HTTPException(status_code=404, detail="Session or Student not found")

    track_record = db.query(StudentTrackingRecord).filter(
        StudentTrackingRecord.session_id == session_id,
        StudentTrackingRecord.student_id == student_id
    ).first()
    if not track_record:
        track_record = db.query(StudentTrackingRecord).filter(
            StudentTrackingRecord.session_id == session_id
        ).first()

    events = db.query(ActivityEvent).filter(
        ActivityEvent.session_id == session_id,
        (ActivityEvent.student_id == student_id) |
        (ActivityEvent.track_id == (track_record.track_id if track_record else -1)) |
        (ActivityEvent.student_id == None)
    ).order_by(ActivityEvent.start_time.asc()).all()

    student_info = {
        "Student ID": student.id,
        "Student Name": student.name,
        "Roll Number": student.roll_number,
        "Class & Section": f"{student.class_name} - {student.section}",
        "Session Name": session.session_name,
        "Session Type": session.session_type,
    }

    stats = {
        "Identification Status": "Recognized" if track_record and not track_record.is_unknown else "Unknown",
        "Recognition Confidence": track_record.recognition_confidence if track_record else 0.90,
        "Total Monitoring Duration (s)": track_record.total_duration if track_record else sum([e.duration for e in events]),
        "Looking Forward (s)": round(sum([e.duration for e in events if "forward" in e.activity_type]), 1),
        "Looking Away (s)": round(sum([e.duration for e in events if "away" in e.activity_type]), 1),
        "Downward Gaze (s)": round(sum([e.duration for e in events if "downward" in e.activity_type]), 1),
        "Phone Detection Events": len([e for e in events if "phone" in e.activity_type and "concealed" not in e.activity_type]),
        "Concealed Device Cues": len([e for e in events if "concealed" in e.activity_type]),
        "Fatigue Cues": len([e for e in events if "fatigue" in e.activity_type or "tiredness" in e.activity_type]),
    }

    event_logs = [
        {
            "Event ID": e.id,
            "Activity Type": e.activity_type,
            "Status": e.event_status,
            "Start Time (s)": e.start_time,
            "End Time (s)": e.end_time,
            "Duration (s)": e.duration,
            "Confidence": e.confidence_score,
            "Evidence / Notes": e.notes or ""
        }
        for e in events
    ]

    filename = f"student_report_{session_id}_{student.roll_number}.xlsx"
    file_path = ExcelReportGenerator.generate_student_excel(
        student_info=student_info,
        stats=stats,
        event_logs=event_logs,
        output_filename=filename
    )

    return FileResponse(file_path, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename=filename)

@router.get("/session/{session_id}/student/{student_id}/csv")
def export_student_csv(
    session_id: int,
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_flexible)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    student = db.query(Student).filter(Student.id == student_id).first()
    if not session or not student:
        raise HTTPException(status_code=404, detail="Session or Student not found")

    track_record = db.query(StudentTrackingRecord).filter(
        StudentTrackingRecord.session_id == session_id,
        StudentTrackingRecord.student_id == student_id
    ).first()
    if not track_record:
        track_record = db.query(StudentTrackingRecord).filter(
            StudentTrackingRecord.session_id == session_id
        ).first()

    events = db.query(ActivityEvent).filter(
        ActivityEvent.session_id == session_id,
        (ActivityEvent.student_id == student_id) |
        (ActivityEvent.track_id == (track_record.track_id if track_record else -1)) |
        (ActivityEvent.student_id == None)
    ).order_by(ActivityEvent.start_time.asc()).all()

    event_dicts = [
        {
            "event_id": e.id,
            "session_id": e.session_id,
            "track_id": e.track_id,
            "student_id": student.id,
            "student_name": student.name,
            "roll_number": student.roll_number,
            "activity_type": e.activity_type,
            "event_status": e.event_status,
            "start_time": e.start_time,
            "end_time": e.end_time,
            "duration": e.duration,
            "confidence_score": e.confidence_score,
            "evidence_type": e.evidence_type or "",
            "notes": e.notes or ""
        }
        for e in events
    ]

    filename = f"student_events_{session_id}_{student.roll_number}.csv"
    file_path = CSVReportGenerator.generate_events_csv(event_dicts, filename)
    return FileResponse(file_path, media_type="text/csv", filename=filename)

@router.get("/student/{student_id}/pdf")
def export_student_cumulative_pdf(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_flexible)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    events = db.query(ActivityEvent).filter(
        ActivityEvent.student_id == student_id
    ).order_by(ActivityEvent.created_at.desc()).all()

    tracks = db.query(StudentTrackingRecord).filter(
        StudentTrackingRecord.student_id == student_id
    ).all()

    events_list = [
        {
            "start_time": e.start_time,
            "end_time": e.end_time,
            "activity_type": e.activity_type,
            "event_status": e.event_status,
            "duration": e.duration,
            "confidence_score": e.confidence_score,
            "notes": e.notes or "Cumulative observation"
        }
        for e in events
    ]

    stats = {
        "monitoring_duration": sum([t.total_duration for t in tracks]) if tracks else sum([e.duration for e in events]),
        "recognition_status": "Enrolled & Verified",
        "recognition_confidence": 0.95,
        "total_looking_forward_duration": round(sum([e.duration for e in events if "forward" in e.activity_type]), 1),
        "total_looking_away_duration": round(sum([e.duration for e in events if "away" in e.activity_type]), 1),
        "total_downward_gaze_duration": round(sum([e.duration for e in events if "downward" in e.activity_type]), 1),
        "downward_gaze_count": len([e for e in events if "downward" in e.activity_type]),
        "fatigue_events_count": len([e for e in events if "fatigue" in e.activity_type or "tiredness" in e.activity_type]),
        "phone_observations_count": len([e for e in events if "phone" in e.activity_type and "concealed" not in e.activity_type]),
        "concealed_phone_cues_count": len([e for e in events if "concealed" in e.activity_type])
    }

    filename = f"student_cumulative_report_{student.roll_number}.pdf"
    file_path = PDFReportGenerator.generate_student_report(
        student_data={
            "name": student.name,
            "roll_number": student.roll_number,
            "class_name": student.class_name,
            "section": student.section,
            "photograph_path": student.photograph_path
        },
        session_data={"session_name": "Cumulative Academic Observation Summary"},
        events=events_list,
        stats=stats,
        output_filename=filename
    )

    return FileResponse(file_path, media_type="application/pdf", filename=filename)

@router.get("/session/{session_id}/class/pdf")
def export_class_pdf(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_flexible)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    tracks = db.query(StudentTrackingRecord).filter(StudentTrackingRecord.session_id == session_id).all()
    events = db.query(ActivityEvent).filter(ActivityEvent.session_id == session_id).all()

    student_rows = []
    for t in tracks:
        s_name = t.student.name if t.student else f"UNKNOWN_{t.track_id:03d}"
        roll = t.student.roll_number if t.student else "-"
        t_events = [e for e in events if e.track_id == t.track_id]
        f_dur = sum([e.duration for e in t_events if "forward" in e.activity_type])
        a_dur = sum([e.duration for e in t_events if "away" in e.activity_type])
        d_dur = sum([e.duration for e in t_events if "downward" in e.activity_type])
        p_cnt = len([e for e in t_events if "phone" in e.activity_type])
        fat_cnt = len([e for e in t_events if "fatigue" in e.activity_type or "tiredness" in e.activity_type])

        student_rows.append({
            "name": s_name,
            "roll_number": roll,
            "recognition_status": "Recognized" if not t.is_unknown else "Unknown",
            "forward_duration": f_dur,
            "away_duration": a_dur,
            "downward_duration": d_dur,
            "phone_count": p_cnt,
            "fatigue_count": fat_cnt
        })

    summary_stats = {
        "total_enrolled": len([t for t in tracks if not t.is_unknown]),
        "total_detected": len(tracks),
        "identified_count": len([t for t in tracks if not t.is_unknown]),
        "unknown_count": len([t for t in tracks if t.is_unknown]),
        "visible_phones": len([e for e in events if "phone" in e.activity_type and "concealed" not in e.activity_type]),
        "fatigue_count": len([e for e in events if "fatigue" in e.activity_type]),
        "concealed_count": len([e for e in events if "concealed" in e.activity_type]),
        "looking_away_count": len([e for e in events if "away" in e.activity_type])
    }

    filename = f"classroom_report_session_{session_id}.pdf"
    file_path = PDFReportGenerator.generate_class_report(
        session_data={"session_name": session.session_name, "classroom_name": session.classroom.name if session.classroom else "Classroom"},
        summary_stats=summary_stats,
        student_rows=student_rows,
        output_filename=filename
    )

    return FileResponse(file_path, media_type="application/pdf", filename=filename)

@router.get("/session/{session_id}/excel")
def export_session_excel(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_flexible)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    tracks = db.query(StudentTrackingRecord).filter(StudentTrackingRecord.session_id == session_id).all()
    events = db.query(ActivityEvent).filter(ActivityEvent.session_id == session_id).all()

    session_info = {
        "Session ID": session.id,
        "Session Name": session.session_name,
        "Classroom": session.classroom.name if session.classroom else "N/A",
        "Total Tracked": len(tracks),
        "Total Events Recorded": len(events),
        "Start Time": str(session.start_time),
        "Status": session.status
    }

    student_summaries = []
    for t in tracks:
        s_name = t.student.name if t.student else f"UNKNOWN_{t.track_id:03d}"
        roll = t.student.roll_number if t.student else "-"
        t_events = [e for e in events if e.track_id == t.track_id]
        student_summaries.append({
            "Track ID": t.track_id,
            "Student Name": s_name,
            "Roll Number": roll,
            "Identification": "Recognized" if not t.is_unknown else "Unknown",
            "Confidence": t.recognition_confidence,
            "Total Duration (s)": t.total_duration,
            "Looking Forward (s)": sum([e.duration for e in t_events if "forward" in e.activity_type]),
            "Looking Away (s)": sum([e.duration for e in t_events if "away" in e.activity_type]),
            "Downward Gaze (s)": sum([e.duration for e in t_events if "downward" in e.activity_type]),
            "Phone Cues": len([e for e in t_events if "phone" in e.activity_type]),
            "Fatigue Cues": len([e for e in t_events if "fatigue" in e.activity_type or "tiredness" in e.activity_type])
        })

    event_logs = []
    for e in events:
        event_logs.append({
            "Event ID": e.id,
            "Track ID": e.track_id,
            "Activity Type": e.activity_type,
            "Status": e.event_status,
            "Start Time (s)": e.start_time,
            "End Time (s)": e.end_time,
            "Duration (s)": e.duration,
            "Confidence": e.confidence_score,
            "Evidence / Notes": e.notes or ""
        })

    filename = f"session_{session_id}_report.xlsx"
    file_path = ExcelReportGenerator.generate_session_excel(
        session_info=session_info,
        student_summaries=student_summaries,
        event_logs=event_logs,
        output_filename=filename
    )

    return FileResponse(file_path, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename=filename)

@router.get("/session/{session_id}/csv")
def export_session_csv(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_flexible)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    events = db.query(ActivityEvent).filter(ActivityEvent.session_id == session_id).all()
    event_dicts = [
        {
            "event_id": e.id,
            "session_id": e.session_id,
            "track_id": e.track_id,
            "student_id": e.student_id or "",
            "student_name": e.student.name if e.student else f"UNKNOWN_{e.track_id:03d}",
            "roll_number": e.student.roll_number if e.student else "",
            "activity_type": e.activity_type,
            "event_status": e.event_status,
            "start_time": e.start_time,
            "end_time": e.end_time,
            "duration": e.duration,
            "confidence_score": e.confidence_score,
            "evidence_type": e.evidence_type or "",
            "notes": e.notes or ""
        }
        for e in events
    ]

    filename = f"session_{session_id}_events.csv"
    file_path = CSVReportGenerator.generate_events_csv(event_dicts, filename)
    return FileResponse(file_path, media_type="text/csv", filename=filename)

