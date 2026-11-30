from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import ActivityEvent, Student, MonitoringSession, User
from app.schemas.schemas import ActivityEventResponse
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/events", tags=["Event Timeline"])

@router.get("/", response_model=List[ActivityEventResponse])
def query_events(
    session_id: Optional[int] = None,
    student_id: Optional[int] = None,
    activity_type: Optional[str] = None,
    event_status: Optional[str] = None,
    min_confidence: Optional[float] = None,
    search: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(ActivityEvent)

    if session_id:
        query = query.filter(ActivityEvent.session_id == session_id)
    if student_id:
        query = query.filter(ActivityEvent.student_id == student_id)
    if activity_type:
        query = query.filter(ActivityEvent.activity_type.ilike(f"%{activity_type}%"))
    if event_status:
        query = query.filter(ActivityEvent.event_status == event_status)
    if min_confidence:
        query = query.filter(ActivityEvent.confidence_score >= min_confidence)
    if search:
        query = query.filter(
            (ActivityEvent.activity_type.ilike(f"%{search}%")) |
            (ActivityEvent.notes.ilike(f"%{search}%"))
        )

    return query.order_by(ActivityEvent.start_time.desc()).limit(limit).all()

