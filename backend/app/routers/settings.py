import os
from pathlib import Path
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import SystemSetting, User
from app.services.auth_service import get_current_user
from app.config import settings

router = APIRouter(prefix="/settings", tags=["System Settings"])

DEFAULT_SETTINGS = {
    "face_threshold": "0.55",
    "phone_threshold": "0.50",
    "fatigue_duration": "2.0",
    "frame_skip": "2"
}

@router.get("/")
def get_system_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    all_settings = db.query(SystemSetting).all()
    settings_dict = dict(DEFAULT_SETTINGS)
    for s in all_settings:
        settings_dict[s.key] = s.value

    db_path = str(settings.DATABASE_URL).replace("sqlite:///", "")
    db_abs = Path(db_path).resolve()
    db_size_bytes = os.path.getsize(db_abs) if os.path.exists(db_abs) else 0

    return {
        "faceThreshold": float(settings_dict.get("face_threshold", 0.55)),
        "phoneThreshold": float(settings_dict.get("phone_threshold", 0.50)),
        "fatigueDuration": float(settings_dict.get("fatigue_duration", 2.0)),
        "frameSkip": int(settings_dict.get("frame_skip", 2)),
        "databaseInfo": {
            "path": str(db_abs),
            "filename": os.path.basename(db_abs),
            "size_kb": round(db_size_bytes / 1024, 2),
            "engine": "SQLite 3",
            "uploads_path": str(settings.UPLOADS_DIR.resolve()),
            "reports_path": str(settings.REPORTS_DIR.resolve())
        }
    }

@router.post("/")
def save_system_settings(
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    key_mapping = {
        "faceThreshold": "face_threshold",
        "phoneThreshold": "phone_threshold",
        "fatigueDuration": "fatigue_duration",
        "frameSkip": "frame_skip"
    }

    for req_key, db_key in key_mapping.items():
        if req_key in payload:
            val_str = str(payload[req_key])
            row = db.query(SystemSetting).filter(SystemSetting.key == db_key).first()
            if row:
                row.value = val_str
            else:
                row = SystemSetting(key=db_key, value=val_str)
                db.add(row)

    db.commit()
    return {"message": "Settings saved successfully", "status": "success"}
