from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    email: str
    full_name: str
    role: str
    student_id: Optional[int] = None

class TokenPayload(BaseModel):
    sub: Optional[str] = None
    role: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    role: Optional[str] = "teacher"
    department: Optional[str] = None
    employee_id: Optional[str] = None
    phone: Optional[str] = None
    roll_number: Optional[str] = None
    class_name: Optional[str] = None
    section: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    student_id: Optional[int] = None
    roll_number: Optional[str] = None
    class_name: Optional[str] = None
    section: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Student Schemas
class StudentBase(BaseModel):
    roll_number: str
    name: str
    email: Optional[str] = None
    class_name: Optional[str] = None
    section: Optional[str] = None

class StudentCreate(StudentBase):
    consent_given: bool = True

class StudentUpdate(BaseModel):
    roll_number: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    class_name: Optional[str] = None
    section: Optional[str] = None
    consent_given: Optional[bool] = None

class StudentResponse(StudentBase):
    id: int
    photograph_path: Optional[str] = None
    face_enrolled: bool
    consent_given: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Classroom Schemas
class ClassroomBase(BaseModel):
    name: str
    code: str
    section: Optional[str] = None
    room_number: Optional[str] = None
    description: Optional[str] = None

class ClassroomCreate(ClassroomBase):
    pass

class ClassroomUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    section: Optional[str] = None
    room_number: Optional[str] = None
    description: Optional[str] = None

class ClassroomResponse(ClassroomBase):
    id: int
    teacher_id: Optional[int] = None
    student_count: Optional[int] = 0
    created_at: datetime

    class Config:
        from_attributes = True

# System Settings Schemas
class SystemSettingsModel(BaseModel):
    face_match_threshold: float = 0.55
    face_detection_confidence: float = 0.50
    person_detection_confidence: float = 0.40
    phone_detection_confidence: float = 0.52
    ear_threshold: float = 0.22
    mar_threshold_talking: float = 0.25
    mar_threshold_yawn: float = 0.48
    head_downward_pitch: float = 16.0
    head_away_yaw: float = 22.0
    fatigue_duration_seconds: float = 2.5
    concealed_phone_threshold: int = 3
    active_attendance_percent: float = 65.0
    database_path: Optional[str] = None
    photos_path: Optional[str] = None
    reports_path: Optional[str] = None

class AssignStudentsRequest(BaseModel):
    student_ids: List[int]

# Session Schemas
class SessionCreate(BaseModel):
    session_name: str
    classroom_id: int
    session_type: str = "live" # live or recorded
    camera_id: Optional[int] = None
    video_source_path: Optional[str] = None

class SessionResponse(BaseModel):
    id: int
    session_name: str
    classroom_id: int
    teacher_id: Optional[int] = None
    camera_id: Optional[int] = None
    session_type: str
    status: str
    video_source_path: Optional[str] = None
    total_frames: int
    processed_frames: int
    fps: float
    start_time: datetime
    end_time: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Activity & Observation Schemas
class ExpressionObservationResponse(BaseModel):
    id: int
    session_id: int
    track_id: int
    student_id: Optional[int] = None
    expression: str
    confidence: float
    video_timestamp: float
    frame_number: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class BehaviourObservationResponse(BaseModel):
    id: int
    session_id: int
    track_id: int
    student_id: Optional[int] = None
    gaze_direction: str
    head_position: str
    eye_status: str
    lip_movement: str
    confidence: float
    video_timestamp: float
    frame_number: int
    status: str

    class Config:
        from_attributes = True

class PhoneEventResponse(BaseModel):
    id: int
    session_id: int
    track_id: int
    student_id: Optional[int] = None
    event_classification: str
    confidence: float
    video_timestamp: float
    frame_number: int
    is_confirmed: bool
    notes: Optional[str] = None

    class Config:
        from_attributes = True

class FatigueEventResponse(BaseModel):
    id: int
    session_id: int
    track_id: int
    student_id: Optional[int] = None
    fatigue_type: str
    start_time: float
    end_time: float
    duration: float
    confidence: float
    evidence_cues: Optional[List[str]] = None
    status: str

    class Config:
        from_attributes = True

class ActivityEventResponse(BaseModel):
    id: int
    session_id: int
    track_id: int
    student_id: Optional[int] = None
    activity_type: str
    event_status: str
    start_time: float
    end_time: float
    duration: float
    confidence_score: float
    evidence_type: Optional[str] = None
    video_timestamp: float
    notes: Optional[str] = None

    class Config:
        from_attributes = True

class ProcessingJobResponse(BaseModel):
    id: int
    session_id: int
    status: str
    progress_percent: float
    current_fps: float
    total_frames: int
    processed_frames: int
    error_message: Optional[str] = None

    class Config:
        from_attributes = True

class StudentReportResponse(BaseModel):
    student_info: StudentResponse
    monitoring_duration: float
    recognition_status: str
    recognition_confidence: float
    expression_summary: Dict[str, int]
    gaze_analysis: Dict[str, float] # in seconds
    head_position_analysis: Dict[str, float]
    phone_observations: Dict[str, int]
    fatigue_observations: Dict[str, int]
    timeline_events: List[ActivityEventResponse]
    is_active: Optional[bool] = True
    activity_status: Optional[str] = "Active"
    reasons: Optional[List[str]] = []

class ClassDashboardResponse(BaseModel):
    session_id: int
    session_name: str
    total_enrolled_students: int
    total_students_detected: int
    currently_visible_students: int
    identified_students_count: int
    unknown_students_count: int
    visible_phone_detections: int
    concealed_phone_observations: int
    fatigue_observations: int
    looking_away_observations: int
    expressions_breakdown: Dict[str, int]
    activity_timeline: List[Dict[str, Any]]
    recent_events: List[ActivityEventResponse]
