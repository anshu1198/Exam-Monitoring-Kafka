from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, List
from app.datasets.adapter import ExamDatasetAdapter

router = APIRouter(prefix="/datasets", tags=["Dataset Integration & Adapters"])
dataset_adapter = ExamDatasetAdapter()

@router.get("/info")
def get_dataset_info():
    """Returns metadata, subgroup taxonomy, videos, and license for the active benchmark dataset."""
    manifest = dataset_adapter.load_manifest()
    return manifest

@router.get("/videos")
def list_benchmark_videos():
    """Lists benchmark evaluation video records and their associated subgroup annotations."""
    manifest = dataset_adapter.load_manifest()
    return {
        "videos": manifest.get("videos", []),
        "subgroups": manifest.get("subgroups", {}),
        "total_count": len(manifest.get("videos", []))
    }
