from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON, Enum
)
from sqlalchemy.orm import relationship
from app.database.session import Base
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"

class SessionType(str, enum.Enum):
    LIVE = "live"
    RECORDED = "recorded"

class SessionStatus(str, enum.Enum):
    CREATED = "created"
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"

class EventStatus(str, enum.Enum):
    CONFIRMED = "CONFIRMED"
    POSSIBLE = "POSSIBLE"
    UNCERTAIN = "UNCERTAIN"
    NOT_OBSERVABLE = "NOT_OBSERVABLE"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default=UserRole.TEACHER.value)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    teacher = relationship("Teacher", back_populates="user", uselist=False)
    student = relationship("Student", back_populates="user", uselist=False)

class Teacher(Base):
    __tablename__ = "teachers"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    employee_id = Column(String(100), unique=True, index=True, nullable=True)
    department = Column(String(100), nullable=True)
    phone = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="teacher")
    classrooms = relationship("Classroom", back_populates="teacher")
    monitoring_sessions = relationship("MonitoringSession", back_populates="teacher")

class Classroom(Base):
    __tablename__ = "classrooms"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    code = Column(String(50), unique=True, index=True, nullable=False)
    section = Column(String(50), nullable=True)
    room_number = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    teacher = relationship("Teacher", back_populates="classrooms")
    students = relationship("ClassroomStudentAssignment", back_populates="classroom", cascade="all, delete-orphan")
    monitoring_sessions = relationship("MonitoringSession", back_populates="classroom")
    cameras = relationship("Camera", back_populates="classroom")

class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    roll_number = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(200), index=True, nullable=False)
    email = Column(String(255), nullable=True)
    class_name = Column(String(100), nullable=True)
    section = Column(String(50), nullable=True)
    photograph_path = Column(String(500), nullable=True)
    face_enrolled = Column(Boolean, default=False)
    consent_given = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="student")
    enrolment = relationship("StudentFaceEnrolment", back_populates="student", uselist=False, cascade="all, delete-orphan")
    classrooms = relationship("ClassroomStudentAssignment", back_populates="student", cascade="all, delete-orphan")
    tracking_records = relationship("StudentTrackingRecord", back_populates="student")
    activity_events = relationship("ActivityEvent", back_populates="student")

class ClassroomStudentAssignment(Base):
    __tablename__ = "classroom_student_assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    classroom_id = Column(Integer, ForeignKey("classrooms.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    enrolled_at = Column(DateTime, default=datetime.utcnow)
    
    classroom = relationship("Classroom", back_populates="students")
    student = relationship("Student", back_populates="classrooms")

class StudentFaceEnrolment(Base):
    __tablename__ = "student_face_enrolments"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), unique=True, nullable=False)
    embedding_data = Column(JSON, nullable=False) # List of 128 float values
    quality_score = Column(Float, default=1.0)
    image_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    student = relationship("Student", back_populates="enrolment")

class Camera(Base):
    __tablename__ = "cameras"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    source_type = Column(String(50), default="webcam") # webcam, rtsp, file
    connection_url = Column(String(500), default="0") # "0" for webcam or rtsp://...
    classroom_id = Column(Integer, ForeignKey("classrooms.id"), nullable=True)
    status = Column(String(50), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    classroom = relationship("Classroom", back_populates="cameras")
    monitoring_sessions = relationship("MonitoringSession", back_populates="camera")

class MonitoringSession(Base):
    __tablename__ = "monitoring_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_name = Column(String(200), nullable=False)
    classroom_id = Column(Integer, ForeignKey("classrooms.id"), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)
    camera_id = Column(Integer, ForeignKey("cameras.id"), nullable=True)
    session_type = Column(String(50), default=SessionType.LIVE.value)
    status = Column(String(50), default=SessionStatus.CREATED.value)
    video_source_path = Column(String(500), nullable=True)
    fps = Column(Float, default=30.0)
    total_frames = Column(Integer, default=0)
    processed_frames = Column(Integer, default=0)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    classroom = relationship("Classroom", back_populates="monitoring_sessions")
    teacher = relationship("Teacher", back_populates="monitoring_sessions")
    camera = relationship("Camera", back_populates="monitoring_sessions")
    tracking_records = relationship("StudentTrackingRecord", back_populates="session", cascade="all, delete-orphan")
    expression_observations = relationship("FacialExpressionObservation", back_populates="session", cascade="all, delete-orphan")
    behaviour_observations = relationship("FacialBehaviourObservation", back_populates="session", cascade="all, delete-orphan")
    phone_events = relationship("PhoneDetectionEvent", back_populates="session", cascade="all, delete-orphan")
    fatigue_events = relationship("FatigueDetectionEvent", back_populates="session", cascade="all, delete-orphan")
    activity_events = relationship("ActivityEvent", back_populates="session", cascade="all, delete-orphan")
    processing_job = relationship("ProcessingJob", back_populates="session", uselist=False, cascade="all, delete-orphan")
    reports = relationship("GeneratedReport", back_populates="session", cascade="all, delete-orphan")

class StudentTrackingRecord(Base):
    __tablename__ = "student_tracking_records"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("monitoring_sessions.id"), nullable=False)
    track_id = Column(Integer, nullable=False, index=True) # Multi-object tracking ID
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True) # Resolved student ID, or NULL if UNKNOWN
    first_seen_time = Column(Float, default=0.0) # Seconds into video or timestamp
    last_seen_time = Column(Float, default=0.0)
    total_duration = Column(Float, default=0.0)
    recognition_confidence = Column(Float, default=0.0)
    is_unknown = Column(Boolean, default=True)
    
    session = relationship("MonitoringSession", back_populates="tracking_records")
    student = relationship("Student", back_populates="tracking_records")

class FacialExpressionObservation(Base):
    __tablename__ = "facial_expression_observations"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("monitoring_sessions.id"), nullable=False)
    track_id = Column(Integer, nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)
    expression = Column(String(50), nullable=False) # Neutral, Happy, Sad, Angry, Surprised, Fearful, Disgust, Confused, Bored
    confidence = Column(Float, nullable=False)
    video_timestamp = Column(Float, nullable=False)
    frame_number = Column(Integer, nullable=False)
    status = Column(String(50), default=EventStatus.CONFIRMED.value)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("MonitoringSession", back_populates="expression_observations")

class FacialBehaviourObservation(Base):
    __tablename__ = "facial_behaviour_observations"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("monitoring_sessions.id"), nullable=False)
    track_id = Column(Integer, nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)
    gaze_direction = Column(String(50), nullable=False) # forward, downward, left, right, away, repeated_downward
    head_position = Column(String(50), nullable=False) # normal, downward_tilted, turned_left, turned_right, head_dropped, repeated_movement
    eye_status = Column(String(50), default="open") # open, closed, prolonged_closure, blinking
    lip_movement = Column(String(50), default="none") # none, visible_movement, talking_like, yawning_like
    confidence = Column(Float, default=0.8)
    video_timestamp = Column(Float, nullable=False)
    frame_number = Column(Integer, nullable=False)
    status = Column(String(50), default=EventStatus.CONFIRMED.value)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("MonitoringSession", back_populates="behaviour_observations")

class PhoneDetectionEvent(Base):
    __tablename__ = "phone_detection_events"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("monitoring_sessions.id"), nullable=False)
    track_id = Column(Integer, nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)
    # PHONE_VISIBLE, POSSIBLE_PHONE_INTERACTION, POSSIBLE_CONCEALED_DEVICE_INTERACTION, NOT_CONFIRMED, NOT_OBSERVABLE
    event_classification = Column(String(100), nullable=False)
    confidence = Column(Float, nullable=False)
    video_timestamp = Column(Float, nullable=False)
    frame_number = Column(Integer, nullable=False)
    bbox_data = Column(JSON, nullable=True)
    is_confirmed = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("MonitoringSession", back_populates="phone_events")

class FatigueDetectionEvent(Base):
    __tablename__ = "fatigue_detection_events"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("monitoring_sessions.id"), nullable=False)
    track_id = Column(Integer, nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)
    # POSSIBLE_SLEEPING, POSSIBLE_TIREDNESS, YAWNING_EPISODE, PROLONGED_EYE_CLOSURE
    fatigue_type = Column(String(100), nullable=False)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    duration = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    evidence_cues = Column(JSON, nullable=True) # list of cues: ["prolonged_eye_closure", "head_dropping"]
    status = Column(String(50), default=EventStatus.POSSIBLE.value)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("MonitoringSession", back_populates="fatigue_events")

class ActivityEvent(Base):
    __tablename__ = "activity_events"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("monitoring_sessions.id"), nullable=False)
    track_id = Column(Integer, nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True)
    activity_type = Column(String(100), nullable=False) # e.g. looking_forward, looking_away, downward_gaze, phone_visible, concealed_device_cue, possible_tiredness, etc.
    event_status = Column(String(50), default=EventStatus.CONFIRMED.value) # CONFIRMED, POSSIBLE, UNCERTAIN, NOT_OBSERVABLE
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    duration = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)
    evidence_type = Column(String(200), nullable=True)
    video_timestamp = Column(Float, nullable=False)
    bbox = Column(JSON, nullable=True)
    frame_number = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("MonitoringSession", back_populates="activity_events")
    student = relationship("Student", back_populates="activity_events")

class ProcessingJob(Base):
    __tablename__ = "processing_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("monitoring_sessions.id"), unique=True, nullable=False)
    job_type = Column(String(50), default="recorded_video_analysis")
    status = Column(String(50), default="pending") # pending, processing, completed, failed
    progress_percent = Column(Float, default=0.0)
    current_fps = Column(Float, default=0.0)
    total_frames = Column(Integer, default=0)
    processed_frames = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("MonitoringSession", back_populates="processing_job")

class GeneratedReport(Base):
    __tablename__ = "generated_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("monitoring_sessions.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=True) # Null for class-level report
    report_type = Column(String(50), nullable=False) # individual_pdf, class_pdf, excel, csv
    file_path = Column(String(500), nullable=False)
    file_format = Column(String(20), nullable=False) # pdf, xlsx, csv
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("MonitoringSession", back_populates="reports")

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False) # e.g. BIOMETRIC_ENROLMENT, BIOMETRIC_PURGE, REPORT_EXPORT, SESSION_START
    target_type = Column(String(50), nullable=True) # student, session, classroom
    target_id = Column(Integer, nullable=True)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")

class SystemSetting(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)
    value = Column(String(500), nullable=False)
    description = Column(String(255), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# ==========================================
# RESEARCH & KAFKA BENCHMARKING ENTITIES
# ==========================================

class DatasetMetadata(Base):
    __tablename__ = "dataset_metadata"

    id = Column(Integer, primary_key=True, index=True)
    dataset_name = Column(String(150), unique=True, nullable=False)
    version = Column(String(50), default="1.0")
    source_url = Column(String(500), nullable=True)
    total_videos = Column(Integer, default=0)
    total_duration_minutes = Column(Float, default=0.0)
    subgroups_json = Column(JSON, nullable=True)
    license = Column(String(100), default="Research / Academic Use")
    created_at = Column(DateTime, default=datetime.utcnow)

    experiments = relationship("BenchmarkExperiment", back_populates="dataset")

class PipelineConfiguration(Base):
    __tablename__ = "pipeline_configurations"

    id = Column(Integer, primary_key=True, index=True)
    pipeline_code = Column(String(50), unique=True, nullable=False) # pipeline_a_direct, pipeline_b_kafka, pipeline_c_ondevice
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    is_kafka_enabled = Column(Boolean, default=False)
    on_device_cv = Column(Boolean, default=False)
    batch_size = Column(Integer, default=1)
    sampling_fps = Column(Float, default=30.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    runs = relationship("ExperimentRun", back_populates="pipeline_config")

class BenchmarkExperiment(Base):
    __tablename__ = "benchmark_experiments"

    id = Column(Integer, primary_key=True, index=True)
    experiment_id = Column(String(100), unique=True, index=True, nullable=False) # e.g. EXP-20261124-001
    research_title = Column(String(255), default="A Reproducible Benchmark of Exam Monitoring Pipelines: A Kafka Study")
    dataset_id = Column(Integer, ForeignKey("dataset_metadata.id"), nullable=True)
    status = Column(String(50), default="COMPLETED") # RUNNING, COMPLETED, FAILED
    iterations = Column(Integer, default=1)
    frames_evaluated = Column(Integer, default=0)
    hardware_summary = Column(JSON, nullable=True)
    summary_findings = Column(JSON, nullable=True)
    recommended_pipeline = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    dataset = relationship("DatasetMetadata", back_populates="experiments")
    runs = relationship("ExperimentRun", back_populates="experiment", cascade="all, delete-orphan")
    fairness_audits = relationship("FairnessAuditRecord", back_populates="experiment", cascade="all, delete-orphan")

class ExperimentRun(Base):
    __tablename__ = "experiment_runs"

    id = Column(Integer, primary_key=True, index=True)
    experiment_id = Column(Integer, ForeignKey("benchmark_experiments.id"), nullable=False)
    pipeline_config_id = Column(Integer, ForeignKey("pipeline_configurations.id"), nullable=True)
    pipeline_code = Column(String(50), nullable=False) # pipeline_a_direct, pipeline_b_kafka, pipeline_c_ondevice
    iteration_number = Column(Integer, default=1)
    duration_sec = Column(Float, default=0.0)
    frames_processed = Column(Integer, default=0)
    fps = Column(Float, default=0.0)
    events_generated = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    experiment = relationship("BenchmarkExperiment", back_populates="runs")
    pipeline_config = relationship("PipelineConfiguration", back_populates="runs")
    metrics = relationship("BenchmarkMetricRecord", back_populates="run", cascade="all, delete-orphan")

class BenchmarkMetricRecord(Base):
    __tablename__ = "benchmark_metric_records"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("experiment_runs.id"), nullable=False)
    metric_category = Column(String(50), nullable=False) # PERFORMANCE, ACCURACY, RESOURCE, COST
    metric_name = Column(String(100), nullable=False) # mean_latency_ms, p95_latency_ms, f1_score, avg_cpu_percent, cost_usd
    metric_value = Column(Float, nullable=False)
    unit = Column(String(30), nullable=True)
    metadata_json = Column(JSON, nullable=True)

    run = relationship("ExperimentRun", back_populates="metrics")

class KafkaEventRecord(Base):
    __tablename__ = "kafka_event_records"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(String(100), unique=True, index=True, nullable=False)
    session_id = Column(Integer, nullable=True)
    topic = Column(String(100), index=True, nullable=False)
    event_type = Column(String(100), index=True, nullable=False)
    partition = Column(Integer, default=0)
    kafka_offset = Column(Integer, nullable=True)
    produced_timestamp = Column(DateTime, default=datetime.utcnow)
    consumed_timestamp = Column(DateTime, nullable=True)
    latency_ms = Column(Float, default=0.0)
    payload_json = Column(JSON, nullable=True)
    status = Column(String(50), default="PRODUCED") # PRODUCED, CONSUMED, DEAD_LETTER

class SystemPerformanceMetric(Base):
    __tablename__ = "system_performance_metrics"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    cpu_percent = Column(Float, default=0.0)
    memory_mb = Column(Float, default=0.0)
    gpu_percent = Column(Float, nullable=True)
    kafka_broker_status = Column(String(50), default="ONLINE")
    active_producers = Column(Integer, default=1)
    active_consumers = Column(Integer, default=1)
    consumer_lag = Column(Integer, default=0)

class FairnessAuditRecord(Base):
    __tablename__ = "fairness_audit_records"

    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(String(100), unique=True, index=True, nullable=False)
    experiment_id = Column(Integer, ForeignKey("benchmark_experiments.id"), nullable=True)
    subgroup_dimension = Column(String(50), nullable=False) # lighting, camera_angle, occlusion
    subgroup_name = Column(String(100), nullable=False) # Bright, Dim, Angled, Partial
    sample_size = Column(Integer, default=0)
    tpr = Column(Float, default=0.0)
    fpr = Column(Float, default=0.0)
    fnr = Column(Float, default=0.0)
    precision = Column(Float, default=0.0)
    recall = Column(Float, default=0.0)
    f1_score = Column(Float, default=0.0)
    failure_rate = Column(Float, default=0.0)
    disparity_ratio = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    experiment = relationship("BenchmarkExperiment", back_populates="fairness_audits")

class EvaluationSummary(Base):
    __tablename__ = "evaluation_summaries"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    summary_type = Column(String(50), default="BENCHMARK_AND_FAIRNESS")
    report_path = Column(String(500), nullable=True)
    metrics_snapshot = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


