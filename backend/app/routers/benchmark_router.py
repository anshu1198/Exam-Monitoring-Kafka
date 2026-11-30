from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from fastapi.responses import FileResponse, PlainTextResponse
from typing import Dict, Any, List, Optional
from pathlib import Path
from app.benchmarking.runner import benchmark_engine

router = APIRouter(prefix="/benchmarks", tags=["Reproducible Benchmarking Engine"])

@router.post("/run")
def trigger_benchmark(
    max_frames: int = Query(default=35, ge=10, le=300),
    iterations: int = Query(default=1, ge=1, le=5)
):
    """
    Executes a multi-pipeline comparative benchmark (Pipeline A vs Pipeline B vs Pipeline C).
    Measures latency (mean, P95, P99), throughput, accuracy, resource usage, and cost.
    """
    try:
        results = benchmark_engine.run_comparison_benchmark(
            max_frames_per_video=max_frames,
            iterations=iterations
        )
        return {
            "status": "success",
            "message": "Comparative benchmark completed successfully.",
            "data": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Benchmark execution error: {str(e)}")

@router.get("/latest")
def get_latest_benchmark_results():
    """Returns the most recent benchmark comparison results."""
    latest_file = benchmark_engine.results_dir / "latest.json"
    if not latest_file.exists():
        # Execute an initial fast benchmark if no results exist yet
        results = benchmark_engine.run_comparison_benchmark(max_frames_per_video=25, iterations=1)
        return results
    import json
    with open(latest_file, "r") as f:
        return json.load(f)

@router.get("/history")
def get_benchmark_experiments_history():
    """Lists all historical benchmark runs and experiment manifests."""
    import json
    experiments = []
    for p in sorted(benchmark_engine.results_dir.glob("EXP-*.json"), reverse=True):
        try:
            with open(p, "r") as f:
                d = json.load(f)
                experiments.append({
                    "experiment_id": d.get("experiment_id"),
                    "timestamp": d.get("timestamp"),
                    "runs_per_pipeline": d.get("runs_per_pipeline"),
                    "winner": d.get("summary", {}).get("recommended_pipeline")
                })
        except Exception:
            pass
    return {"experiments": experiments, "total_count": len(experiments)}

@router.get("/export/{experiment_id}/csv")
def export_benchmark_csv(experiment_id: str):
    """Exports raw benchmark results in CSV format."""
    csv_file = benchmark_engine.results_dir / f"{experiment_id}.csv"
    if not csv_file.exists():
        raise HTTPException(status_code=404, detail="Benchmark CSV file not found.")
    return FileResponse(
        str(csv_file),
        media_type="text/csv",
        filename=f"{experiment_id}_results.csv"
    )

@router.get("/export/{experiment_id}/json")
def export_benchmark_json(experiment_id: str):
    """Exports raw benchmark results in JSON format."""
    json_file = benchmark_engine.results_dir / f"{experiment_id}.json"
    if not json_file.exists():
        raise HTTPException(status_code=404, detail="Benchmark JSON file not found.")
    return FileResponse(
        str(json_file),
        media_type="application/json",
        filename=f"{experiment_id}_results.json"
    )
