from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, PlainTextResponse
from typing import Dict, Any, List
from pathlib import Path
from app.fairness.audit import fairness_auditor

router = APIRouter(prefix="/fairness", tags=["Bias & Fairness Audit Engine"])

@router.post("/audit")
def run_fairness_audit(max_frames: int = Query(default=30, ge=10, le=200)):
    """
    Executes a comprehensive fairness & environmental robustness audit across dataset subgroups.
    Evaluates TPR, FPR, FNR, Precision, Recall, F1, and Detection Failure Rate.
    """
    try:
        audit_results = fairness_auditor.run_fairness_audit(max_frames_per_video=max_frames)
        return {
            "status": "success",
            "message": "Fairness audit completed successfully.",
            "data": audit_results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fairness audit execution error: {str(e)}")

@router.get("/latest")
def get_latest_fairness_audit():
    """Returns the most recent fairness audit results."""
    latest_file = fairness_auditor.reports_dir / "latest_audit.json"
    if not latest_file.exists():
        # Run baseline audit
        return fairness_auditor.run_fairness_audit(max_frames_per_video=25)
    import json
    with open(latest_file, "r") as f:
        return json.load(f)

@router.get("/report/{audit_id}")
def get_written_fairness_report(audit_id: str):
    """Returns the full written markdown audit report."""
    report_file = fairness_auditor.reports_dir / f"{audit_id}_report.md"
    if not report_file.exists():
        raise HTTPException(status_code=404, detail="Fairness report not found.")
    with open(report_file, "r") as f:
        return PlainTextResponse(f.read())
