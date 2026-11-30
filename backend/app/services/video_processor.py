import os
import time
import threading
import cv2
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.config import settings
from app.database.session import SessionLocal
from app.models.entities import (
    MonitoringSession, ProcessingJob, StudentTrackingRecord,
    FacialExpressionObservation, FacialBehaviourObservation,
    PhoneDetectionEvent, FatigueDetectionEvent, ActivityEvent,
    SessionStatus, EventStatus
)
from app.services.student_service import get_enrolled_students_for_classroom
from app.computer_vision.pipeline import ClassroomMonitoringPipeline

class VideoProcessor:
    @staticmethod
    def process_recorded_video_async(session_id: int):
        """Spawns background thread for processing recorded video."""
        thread = threading.Thread(target=VideoProcessor._run_video_pipeline, args=(session_id,))
        thread.daemon = True
        thread.start()

    @staticmethod
    def _run_video_pipeline(session_id: int):
        db: Session = SessionLocal()
        try:
            session = db.query(MonitoringSession).filter(MonitoringSession.id == session_id).first()
            if not session or not session.video_source_path or not os.path.exists(session.video_source_path):
                print(f"Session {session_id} not found or video path missing.")
                return

            job = db.query(ProcessingJob).filter(ProcessingJob.session_id == session_id).first()
            if not job:
                job = ProcessingJob(
                    session_id=session_id,
                    job_type="recorded_video_analysis",
                    status="processing",
                    started_at=datetime.utcnow()
                )
                db.add(job)
                db.commit()
            else:
                job.status = "processing"
                job.started_at = datetime.utcnow()
                db.commit()

            session.status = SessionStatus.IN_PROGRESS.value
            db.commit()

            # Load enrolled students for this classroom
            enrolled_students = get_enrolled_students_for_classroom(db, session.classroom_id)
            pipeline = ClassroomMonitoringPipeline(enrolled_students=enrolled_students)

            cap = cv2.VideoCapture(session.video_source_path)
            if not cap.isOpened():
                job.status = "failed"
                job.error_message = f"Could not open video file: {session.video_source_path}"
                session.status = SessionStatus.FAILED.value
                db.commit()
                return

            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            session.fps = fps
            session.total_frames = total_frames
            job.total_frames = total_frames
            db.commit()

            frame_idx = 0
            start_clock = time.time()
            frame_skip = 2 # Process every 2nd frame for real-time responsiveness and scale

            # Track records dictionary: track_id -> StudentTrackingRecord
            active_tracks = {}

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                frame_idx += 1
                if frame_idx % frame_skip != 0 and frame_idx != 1:
                    continue

                timestamp = frame_idx / fps

                # Process through CV pipeline
                results = pipeline.process_frame(
                    frame=frame,
                    frame_idx=frame_idx,
                    timestamp=timestamp,
                    annotate=False
                )

                tracked_students = results.get("tracked_students", [])
                completed_events = results.get("completed_events", [])

                # Update tracking records
                for s in tracked_students:
                    t_id = s["track_id"]
                    if t_id not in active_tracks:
                        rec = StudentTrackingRecord(
                            session_id=session_id,
                            track_id=t_id,
                            student_id=s["student_id"],
                            first_seen_time=round(timestamp, 2),
                            last_seen_time=round(timestamp, 2),
                            total_duration=0.0,
                            recognition_confidence=s["recognition_confidence"],
                            is_unknown=(s["recognition_status"] == "UNKNOWN")
                        )
                        db.add(rec)
                        active_tracks[t_id] = rec
                    else:
                        rec = active_tracks[t_id]
                        rec.last_seen_time = round(timestamp, 2)
                        rec.total_duration = round(rec.last_seen_time - rec.first_seen_time, 2)
                        if s["student_id"] is not None and rec.student_id is None:
                            rec.student_id = s["student_id"]
                            rec.is_unknown = False
                            rec.recognition_confidence = s["recognition_confidence"]

                    # Periodically save observations (every 10 processed frames to avoid db bottleneck)
                    if frame_idx % (frame_skip * 5) == 0:
                        # Expression Observation
                        if s["expression"] != "NOT_OBSERVABLE":
                            expr_obs = FacialExpressionObservation(
                                session_id=session_id,
                                track_id=t_id,
                                student_id=s["student_id"],
                                expression=s["expression"],
                                confidence=s["expression_confidence"],
                                video_timestamp=round(timestamp, 2),
                                frame_number=frame_idx,
                                status=EventStatus.CONFIRMED.value
                            )
                            db.add(expr_obs)

                        # Behaviour Observation
                        behav_obs = FacialBehaviourObservation(
                            session_id=session_id,
                            track_id=t_id,
                            student_id=s["student_id"],
                            gaze_direction=s["gaze"],
                            head_position=s["head_position"],
                            eye_status=s["eye_status"],
                            lip_movement=s["lip_movement"],
                            confidence=0.85,
                            video_timestamp=round(timestamp, 2),
                            frame_number=frame_idx,
                            status=EventStatus.CONFIRMED.value
                        )
                        db.add(behav_obs)

                        # Phone Event
                        if s["phone_classification"] != "NOT_CONFIRMED":
                            p_event = PhoneDetectionEvent(
                                session_id=session_id,
                                track_id=t_id,
                                student_id=s["student_id"],
                                event_classification=s["phone_classification"],
                                confidence=s["phone_confidence"],
                                video_timestamp=round(timestamp, 2),
                                frame_number=frame_idx,
                                is_confirmed=(s["phone_classification"] in ["PHONE_VISIBLE", "POSSIBLE_PHONE_INTERACTION"]),
                                notes=s.get("expression_description")
                            )
                            db.add(p_event)

                # Save finalized activity events
                for ev in completed_events:
                    act_ev = ActivityEvent(
                        session_id=session_id,
                        track_id=ev["track_id"],
                        student_id=ev["student_id"],
                        activity_type=ev["activity_type"],
                        event_status=ev["event_status"],
                        start_time=ev["start_time"],
                        end_time=ev["end_time"],
                        duration=ev["duration"],
                        confidence_score=ev["confidence_score"],
                        evidence_type=ev.get("evidence_type"),
                        video_timestamp=ev["video_timestamp"],
                        notes=ev.get("notes"),
                        frame_number=frame_idx
                    )
                    db.add(act_ev)

                # Update progress periodically
                if frame_idx % 30 == 0:
                    elapsed = max(0.1, time.time() - start_clock)
                    curr_fps = frame_idx / elapsed
                    job.processed_frames = frame_idx
                    job.current_fps = round(curr_fps, 1)
                    job.progress_percent = round((frame_idx / max(1, total_frames)) * 100.0, 1)
                    session.processed_frames = frame_idx
                    db.commit()

            cap.release()

            # Finalize any ongoing activities for all tracks at the end of video
            final_time = total_frames / fps
            for t_id in active_tracks.keys():
                final_ev = pipeline.temporal_analyzer.finalize_track(t_id, final_time)
                if final_ev:
                    act_ev = ActivityEvent(
                        session_id=session_id,
                        track_id=final_ev["track_id"],
                        student_id=final_ev["student_id"],
                        activity_type=final_ev["activity_type"],
                        event_status=final_ev["event_status"],
                        start_time=final_ev["start_time"],
                        end_time=final_ev["end_time"],
                        duration=final_ev["duration"],
                        confidence_score=final_ev["confidence_score"],
                        evidence_type=final_ev.get("evidence_type"),
                        video_timestamp=final_ev["video_timestamp"],
                        notes=final_ev.get("notes"),
                        frame_number=total_frames
                    )
                    db.add(act_ev)

            # Mark completion
            job.status = "completed"
            job.progress_percent = 100.0
            job.processed_frames = total_frames
            job.completed_at = datetime.utcnow()
            
            session.status = SessionStatus.COMPLETED.value
            session.processed_frames = total_frames
            session.end_time = datetime.utcnow()
            db.commit()

        except Exception as e:
            print(f"Error processing video session {session_id}: {e}")
            if 'job' in locals() and job:
                job.status = "failed"
                job.error_message = str(e)
            if 'session' in locals() and session:
                session.status = SessionStatus.FAILED.value
            db.commit()
        finally:
            db.close()

