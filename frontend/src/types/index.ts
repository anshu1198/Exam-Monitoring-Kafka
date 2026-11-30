export interface User {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  student_id?: number;
  roll_number?: string;
  class_name?: string;
  section?: string;
  created_at: string;
}

export interface Student {
  id: number;
  roll_number: string;
  name: string;
  email?: string;
  class_name?: string;
  section?: string;
  photograph_path?: string;
  face_enrolled: boolean;
  consent_given: boolean;
  created_at: string;
  updated_at: string;
}

export interface Classroom {
  id: number;
  name: string;
  code: string;
  section?: string;
  room_number?: string;
  description?: string;
  teacher_id?: number;
  student_count: number;
  created_at: string;
}

export interface MonitoringSession {
  id: number;
  session_name: string;
  classroom_id: number;
  teacher_id?: number;
  camera_id?: number;
  session_type: 'live' | 'recorded';
  status: 'created' | 'in_progress' | 'paused' | 'completed' | 'failed';
  video_source_path?: string;
  total_frames: number;
  processed_frames: number;
  fps: number;
  start_time: string;
  end_time?: string;
  created_at: string;
}

export interface ActivityEvent {
  id: number;
  session_id: number;
  track_id: number;
  student_id?: number;
  activity_type: string;
  event_status: 'CONFIRMED' | 'POSSIBLE' | 'UNCERTAIN' | 'NOT_OBSERVABLE';
  start_time: number;
  end_time: number;
  duration: number;
  confidence_score: number;
  evidence_type?: string;
  video_timestamp: number;
  notes?: string;
}

export interface TrackedStudentLive {
  track_id: number;
  student_id?: number;
  student_name: string;
  recognition_status: 'RECOGNIZED' | 'UNKNOWN' | 'NOT_OBSERVABLE';
  recognition_confidence: number;
  bbox: number[];
  face_bbox?: number[];
  expression: string;
  expression_confidence: number;
  expression_description: string;
  gaze: string;
  head_position: string;
  neck_position?: string;
  eye_status: string;
  lip_movement: string;
  is_talking?: boolean;
  blink_count?: number;
  is_drowsy?: boolean;
  is_active?: boolean;
  activity_status?: string;
  inactivity_reasons?: string[];
  phone_classification: string;
  phone_confidence: number;
  primary_activity: string;
  fatigue_status: string;
}

export interface ClassDashboardData {
  session_id: number;
  session_name: string;
  total_enrolled_students: number;
  total_students_detected: number;
  currently_visible_students: number;
  identified_students_count: number;
  unknown_students_count: number;
  visible_phone_detections: number;
  concealed_phone_observations: number;
  fatigue_observations: number;
  looking_away_observations: number;
  expressions_breakdown: Record<string, number>;
  activity_timeline: Array<{
    time: string;
    looking_forward: number;
    looking_away: number;
    downward_gaze: number;
    phone: number;
    fatigue: number;
  }>;
  recent_events: ActivityEvent[];
}

export interface StudentReportData {
  student_info: Student;
  monitoring_duration: number;
  recognition_status: string;
  recognition_confidence: number;
  expression_summary: Record<string, number>;
  gaze_analysis: {
    looking_forward_seconds: number;
    looking_away_seconds: number;
    downward_gaze_seconds: number;
  };
  head_position_analysis: {
    normal_seconds: number;
    tilted_seconds: number;
  };
  phone_observations: {
    visible_phones: number;
    concealed_cues: number;
  };
  fatigue_observations: {
    fatigue_events: number;
  };
  timeline_events: ActivityEvent[];
  is_active?: boolean;
  activity_status?: string;
  reasons?: string[];
}

export interface ProcessingJob {
  id: number;
  session_id: number;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  progress_percent: number;
  current_fps: number;
  total_frames: number;
  processed_frames: number;
  error_message?: string;
}

