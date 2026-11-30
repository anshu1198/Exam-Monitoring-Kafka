from collections import defaultdict
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import (
    MonitoringSession, Student, ClassroomStudentAssignment,
    StudentTrackingRecord, FacialExpressionObservation,
    PhoneDetectionEvent, FatigueDetectionEvent, ActivityEvent, User
)
from app.schemas.schemas import ClassDashboardResponse, StudentReportResponse, ActivityEventResponse
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard & Analytics"])

@router.get("/session/{session_id}", response_model=ClassDashboardResponse)
def get_class_dashboard(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Monitoring session not found")

    # Total enrolled students
    total_enrolled = db.query(ClassroomStudentAssignment).filter(
        ClassroomStudentAssignment.classroom_id == session.classroom_id
    ).count()

    # Tracked records
    tracking_records = db.query(StudentTrackingRecord).filter(
        StudentTrackingRecord.session_id == session_id
    ).all()
    
    total_detected = len(tracking_records)
    identified_count = len([t for t in tracking_records if not t.is_unknown and t.student_id is not None])
    unknown_count = total_detected - identified_count

    # Phone Events
    phone_events = db.query(PhoneDetectionEvent).filter(PhoneDetectionEvent.session_id == session_id).all()
    visible_phones = len([p for p in phone_events if p.event_classification in ["PHONE_VISIBLE", "POSSIBLE_PHONE_INTERACTION"]])
    concealed_phones = len([p for p in phone_events if p.event_classification == "POSSIBLE_CONCEALED_DEVICE_INTERACTION"])

    # Fatigue Events
    fatigue_events = db.query(FatigueDetectionEvent).filter(FatigueDetectionEvent.session_id == session_id).all()
    fatigue_count = len(fatigue_events)

    # Activity Events
    activity_events = db.query(ActivityEvent).filter(ActivityEvent.session_id == session_id).order_by(ActivityEvent.start_time.asc()).all()
    looking_away_count = len([a for a in activity_events if a.activity_type in ["looking_away", "head_turned_away"]])

    # Expressions breakdown
    expressions = db.query(FacialExpressionObservation).filter(FacialExpressionObservation.session_id == session_id).all()
    expr_breakdown = defaultdict(int)
    for e in expressions:
        expr_breakdown[e.expression] += 1

    # Activity timeline aggregation (in 30-second bins)
    timeline_bins = defaultdict(lambda: {"looking_forward": 0, "looking_away": 0, "downward_gaze": 0, "phone": 0, "fatigue": 0})
    for a in activity_events:
        bin_idx = int(a.start_time // 15) * 15 # 15s intervals
        bin_key = f"{bin_idx}s"
        if "forward" in a.activity_type:
            timeline_bins[bin_key]["looking_forward"] += 1
        elif "away" in a.activity_type:
            timeline_bins[bin_key]["looking_away"] += 1
        elif "downward" in a.activity_type:
            timeline_bins[bin_key]["downward_gaze"] += 1
        elif "phone" in a.activity_type or "concealed" in a.activity_type:
            timeline_bins[bin_key]["phone"] += 1
        elif "fatigue" in a.activity_type or "tiredness" in a.activity_type or "sleeping" in a.activity_type:
            timeline_bins[bin_key]["fatigue"] += 1

    timeline_data = [{"time": k, **v} for k, v in sorted(timeline_bins.items(), key=lambda x: int(x[0].replace('s', '')))]

    recent_events = [ActivityEventResponse.model_validate(e) for e in reversed(activity_events[-50:])]

    return ClassDashboardResponse(
        session_id=session.id,
        session_name=session.session_name,
        total_enrolled_students=total_enrolled,
        total_students_detected=total_detected,
        currently_visible_students=min(total_detected, 35),
        identified_students_count=identified_count,
        unknown_students_count=unknown_count,
        visible_phone_detections=visible_phones,
        concealed_phone_observations=concealed_phones,
        fatigue_observations=fatigue_count,
        looking_away_observations=looking_away_count,
        expressions_breakdown=dict(expr_breakdown),
        activity_timeline=timeline_data,
        recent_events=recent_events
    )

@router.get("/session/{session_id}/student/{student_id}", response_model=StudentReportResponse)
def get_individual_student_dashboard(
    session_id: int,
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    track_record = db.query(StudentTrackingRecord).filter(
        StudentTrackingRecord.session_id == session_id,
        StudentTrackingRecord.student_id == student_id
    ).first()

    if not track_record:
        track_record = db.query(StudentTrackingRecord).filter(
            StudentTrackingRecord.session_id == session_id
        ).first()

    track_id = track_record.track_id if track_record else None

    # Fetch events for this student or track (including unassigned events in this session)
    events_query = db.query(ActivityEvent).filter(ActivityEvent.session_id == session_id)
    if track_id is not None:
        events_query = events_query.filter(
            (ActivityEvent.student_id == student_id) |
            (ActivityEvent.track_id == track_id) |
            (ActivityEvent.student_id == None)
        )
    else:
        events_query = events_query.filter(
            (ActivityEvent.student_id == student_id) |
            (ActivityEvent.student_id == None)
        )
        
    events = events_query.order_by(ActivityEvent.start_time.asc()).all()

    # Calculate statistics
    forward_dur = sum([e.duration for e in events if "forward" in e.activity_type])
    away_dur = sum([e.duration for e in events if "away" in e.activity_type])
    downward_dur = sum([e.duration for e in events if "downward" in e.activity_type])
    
    phone_obs_count = len([e for e in events if "phone" in e.activity_type])
    fatigue_count = len([e for e in events if "fatigue" in e.activity_type or "tiredness" in e.activity_type or "sleeping" in e.activity_type])

    # Expressions
    expr_obs = db.query(FacialExpressionObservation).filter(
        FacialExpressionObservation.session_id == session_id,
        (FacialExpressionObservation.student_id == student_id) | (FacialExpressionObservation.track_id == track_id)
    ).all() if track_id else []

    expr_counts = defaultdict(int)
    for eo in expr_obs:
        expr_counts[eo.expression] += 1

    # Determine Active vs Not Active and Reasons
    total_dur = max(1.0, track_record.total_duration if track_record else sum([e.duration for e in events]))
    away_ratio = away_dur / total_dur

    reasons = []
    if fatigue_count > 0:
        reasons.append("Signs of drowsiness or prolonged eye closure detected.")
    if phone_obs_count > 0:
        reasons.append(f"Mobile phone usage detected ({phone_obs_count} occurrence{'s' if phone_obs_count > 1 else ''}).")
    if away_ratio > 0.40:
        reasons.append(f"Significant looking away observed ({away_dur:.1f}s away from instruction).")

    reasons = reasons[:3]
    is_active = (len(reasons) == 0)
    activity_status = "Active" if is_active else "Not Active"

    return StudentReportResponse(
        student_info=student,
        monitoring_duration=track_record.total_duration if track_record else sum([e.duration for e in events]),
        recognition_status="Recognized" if track_record and not track_record.is_unknown else "Unknown",
        recognition_confidence=track_record.recognition_confidence if track_record else 0.90,
        expression_summary=dict(expr_counts),
        gaze_analysis={"looking_forward_seconds": round(forward_dur, 2), "looking_away_seconds": round(away_dur, 2), "downward_gaze_seconds": round(downward_dur, 2)},
        head_position_analysis={"normal_seconds": round(forward_dur, 2), "tilted_seconds": round(downward_dur + away_dur, 2)},
        phone_observations={"visible_phones": phone_obs_count, "concealed_cues": len([e for e in events if "concealed" in e.activity_type])},
        fatigue_observations={"fatigue_events": fatigue_count},
        timeline_events=[ActivityEventResponse.model_validate(e) for e in events],
        is_active=is_active,
        activity_status=activity_status,
        reasons=reasons
    )

@router.get("/session/{session_id}/tracks")
def get_session_tracks(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tracks = db.query(StudentTrackingRecord).filter(
        StudentTrackingRecord.session_id == session_id
    ).all()
    results = []
    for t in tracks:
        student_name = t.student.name if t.student else f"UNKNOWN_{t.track_id:03d}"
        roll_no = t.student.roll_number if t.student else "-"
        results.append({
            "track_id": t.track_id,
            "student_id": t.student_id,
            "student_name": student_name,
            "roll_number": roll_no,
            "is_unknown": t.is_unknown,
            "recognition_confidence": t.recognition_confidence,
            "first_seen": t.first_seen_time,
            "last_seen": t.last_seen_time,
            "total_duration": t.total_duration
        })
    return results

@router.get("/my-activity")
def get_my_activity(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    student = current_user.student
    if not student:
        student = db.query(Student).filter(Student.email == current_user.email).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student record not linked to this user account")

    # Find most recent session
    latest_sess = db.query(MonitoringSession).order_by(MonitoringSession.id.desc()).first()
    if not latest_sess:
        return {
            "student_info": {
                "id": student.id,
                "name": student.name,
                "roll_number": student.roll_number,
                "class_name": student.class_name,
                "section": student.section,
                "email": student.email
            },
            "session_id": None,
            "session_name": "No session active",
            "is_active": True,
            "activity_status": "Active",
            "reasons": [],
            "monitoring_duration": 0.0,
            "forward_pct": 95,
            "blink_count": 14,
            "verbal_participation": "Attentive / Listening",
            "phone_status": "None Detected"
        }

    rep = get_individual_student_dashboard(latest_sess.id, student.id, db, current_user)
    rep_dict = rep.model_dump()
    rep_dict["session_id"] = latest_sess.id
    rep_dict["session_name"] = latest_sess.session_name
    return rep_dict


