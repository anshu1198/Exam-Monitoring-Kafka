import os
from pathlib import Path
from pydantic_settings import BaseSettings

# Set YOLO config directory to /tmp to avoid permission issues
os.environ["YOLO_CONFIG_DIR"] = "/tmp/ultralytics"

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "Classroom Student Activity Monitoring System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = "super-secret-classroom-monitoring-key-change-in-production-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 24 hours
    
    # Database
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'database' / 'classroom_monitoring.db'}"
    
    # Storage Paths
    BASE_DIR: Path = BASE_DIR
    MODELS_DIR: Path = BASE_DIR / "models"
    UPLOADS_DIR: Path = BASE_DIR / "uploads"
    REPORTS_DIR: Path = BASE_DIR / "reports"
    DATABASE_DIR: Path = BASE_DIR / "database"
    
    # Computer Vision Parameters
    PERSON_DETECTION_CONFIDENCE: float = 0.40
    FACE_DETECTION_CONFIDENCE: float = 0.50
    FACE_MATCH_THRESHOLD: float = 0.55  # Cosine similarity threshold for SFace/FaceNet
    PHONE_DETECTION_CONFIDENCE: float = 0.35
    
    # Behavioral thresholds
    EAR_THRESHOLD_CLOSED_EYES: float = 0.22 # Eye Aspect Ratio
    MAR_THRESHOLD_YAWN: float = 0.55 # Mouth Aspect Ratio
    HEAD_DOWNWARD_PITCH_DEGREE: float = 16.0
    HEAD_AWAY_YAW_DEGREE: float = 24.0
    FATIGUE_DURATION_SECONDS: float = 3.0 # Continuous or high frequency fatigue cues
    CONCEALED_PHONE_COUNT_THRESHOLD: int = 4 # Downward gaze + hands low combination
    
    class Config:
        case_sensitive = True

settings = Settings()

# Ensure directories exist
settings.MODELS_DIR.mkdir(parents=True, exist_ok=True)
settings.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
(settings.UPLOADS_DIR / "students").mkdir(parents=True, exist_ok=True)
(settings.UPLOADS_DIR / "videos").mkdir(parents=True, exist_ok=True)
settings.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
settings.DATABASE_DIR.mkdir(parents=True, exist_ok=True)
