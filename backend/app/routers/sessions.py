import os
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from app.config import settings
from app.database.session import get_db
from app.models.entities import MonitoringSession, ProcessingJob, SessionStatus, SessionType, User
from app.schemas.schemas import SessionCreate, SessionResponse, ProcessingJobResponse
from app.services.auth_service import get_current_user
from app.services.video_processor import VideoProcessor
from app.services.live_stream_manager import live_stream_manager

router = APIRouter(prefix="/sessions", tags=["Monitoring Sessions"])

@router.get("/", response_model=List[SessionResponse])
def list_sessions(
    classroom_id: Optional[int] = None,
    session_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(MonitoringSession)
    if classroom_id:
        query = query.filter(MonitoringSession.classroom_id == classroom_id)
    if session_type:
        query = query.filter(MonitoringSession.session_type == session_type)
    return query.order_by(MonitoringSession.created_at.desc()).all()

@router.post("/", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(
    session_in: SessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    teacher_id = current_user.teacher.id if current_user.teacher else None
    new_session = MonitoringSession(
        session_name=session_in.session_name,
        classroom_id=session_in.classroom_id,
        teacher_id=teacher_id,
        camera_id=session_in.camera_id,
        session_type=session_in.session_type,
        status=SessionStatus.CREATED.value,
        video_source_path=session_in.video_source_path,
        start_time=datetime.utcnow()
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session

@router.get("/{session_id}", response_model=SessionResponse)
def get_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Monitoring session not found")
    return session

@router.post("/{session_id}/upload-video")
def upload_recorded_video(
    session_id: int,
    video: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Monitoring session not found")

    videos_dir = settings.UPLOADS_DIR / "videos"
    file_ext = Path(video.filename).suffix or ".mp4"
    saved_filename = f"session_{session_id}_{int(datetime.utcnow().timestamp())}{file_ext}"
    saved_path = videos_dir / saved_filename

    with open(saved_path, "wb") as buffer:
        shutil.copyfileobj(video.file, buffer)

    session.video_source_path = str(saved_path)
    session.session_type = SessionType.RECORDED.value
    db.commit()
    return {"message": "Video uploaded successfully.", "file_path": str(saved_path)}

@router.post("/{session_id}/start-processing")
def start_processing_video(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.video_source_path or not os.path.exists(session.video_source_path):
        raise HTTPException(status_code=400, detail="Video file does not exist. Please upload video first.")

    VideoProcessor.process_recorded_video_async(session_id)
    return {"message": f"Processing started for session {session_id}."}

@router.get("/{session_id}/job-status", response_model=ProcessingJobResponse)
def get_job_status(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    job = db.query(ProcessingJob).filter(ProcessingJob.session_id == session_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Processing job not found for this session")
    return job

@router.post("/{session_id}/start-live")
def start_live_monitoring(
    session_id: int,
    camera_source: str = "0",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    live_stream_manager.start_session(session_id, camera_source=camera_source)
    return {"message": f"Live monitoring started for session {session_id}."}

@router.post("/{session_id}/pause-live")
def pause_live_monitoring(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    live_stream_manager.pause_session(session_id)
    return {"message": f"Toggled pause on live session {session_id}."}

@router.post("/{session_id}/complete")
def complete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    live_stream_manager.stop_session(session_id)
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    session.status = SessionStatus.COMPLETED.value
    session.end_time = datetime.utcnow()
    db.commit()
    db.refresh(session)
    return {"message": f"Session {session_id} marked as completed.", "status": session.status}

@router.delete("/{session_id}")
def delete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    live_stream_manager.stop_session(session_id)
    db.delete(session)
    db.commit()
    return {"message": f"Session {session_id} deleted successfully."}


