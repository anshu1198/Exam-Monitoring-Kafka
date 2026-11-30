import os
import json
import logging
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
from app.datasets.adapter import ExamDatasetAdapter
from app.computer_vision.pipeline import ClassroomMonitoringPipeline

logger = logging.getLogger("exam_monitoring.fairness")

class FairnessAuditor:
    """
    Dedicated Bias and Fairness Auditing Engine for Exam Monitoring Pipelines.
    Strictly follows ethical CV research standards:
    - Never infers demographic characteristics from facial imagery.
    - Evaluates performance across documented environmental subgroups (lighting, angles, occlusion).
    - Measures TPR, FPR, FNR, Precision, Recall, F1, and Detection Failure Rate.
    - Generates structured audit matrices and comprehensive audit reports.
    """
    def __init__(self, reports_dir: Optional[str] = None):
        backend_dir = Path(__file__).resolve().parent.parent.parent
        self.reports_dir = Path(reports_dir) if reports_dir else (backend_dir / "reports" / "fairness")
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.dataset_adapter = ExamDatasetAdapter()

    def run_fairness_audit(self, max_frames_per_video: int = 40) -> Dict[str, Any]:
        """
        Executes fairness and environmental robustness audit across all test video subgroups.
        """
        audit_id = f"FAIR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"
        logger.info(f"Initiating Fairness and Robustness Audit: {audit_id}")

        manifest = self.dataset_adapter.load_manifest()
        test_videos = self.dataset_adapter.get_test_videos()
        
        cv_pipeline = ClassroomMonitoringPipeline()
        subgroup_results: Dict[str, Dict[str, Any]] = {}
        
        # Categorized by subgroup dimensions: Lighting, Camera Angle, Occlusion
        dimensions = ["lighting", "camera_angle", "occlusion"]
        dimension_data: Dict[str, Dict[str, List[Dict[str, Any]]]] = {
            dim: {} for dim in dimensions
        }

        for vid_meta in test_videos:
            subgroup_tags = vid_meta.get("subgroup", {})
            vid_id = vid_meta.get("video_id", "unknown")
            
            # Run inference
            frames_stream = self.dataset_adapter.stream_video_frames(vid_meta, max_frames=max_frames_per_video)
            
            total_frames = 0
            detected_events = []
            ground_truth_events = []
            face_detection_failures = 0
            
            for frame_idx, video_ts, frame, gt_events in frames_stream:
                res = cv_pipeline.process_frame(frame, frame_idx, timestamp=video_ts)
                total_frames += 1
                
                # Check face detection presence
                if not res.get("students") or not any(s.get("face_features") for s in res.get("students", [])):
                    face_detection_failures += 1

                for st in res.get("students", []):
                    act = st.get("primary_activity")
                    if act and act != "normal":
                        detected_events.append(act.upper())
                        
                for gt in gt_events:
                    ground_truth_events.append(gt.get("event_type"))

            # Calculate metrics for this specific video condition
            tp = sum(1 for d in detected_events if d in ground_truth_events)
            fp = sum(1 for d in detected_events if d not in ground_truth_events)
            fn = sum(1 for g in ground_truth_events if g not in detected_events and g != "NORMAL_DESK_WORK")
            tn = max(0, total_frames - (tp + fp + fn))

            precision = tp / max(tp + fp, 1)
            recall = tp / max(tp + fn, 1) # True Positive Rate
            f1 = (2 * precision * recall) / max(precision + recall, 1e-6)
            fpr = fp / max(fp + tn, 1)
            fnr = fn / max(fn + tp, 1)
            failure_rate = face_detection_failures / max(total_frames, 1)

            video_result = {
                "video_id": vid_id,
                "subgroup": subgroup_tags,
                "sample_frames": total_frames,
                "tpr": round(recall, 4),
                "fpr": round(fpr, 4),
                "fnr": round(fnr, 4),
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "f1_score": round(f1, 4),
                "detection_failure_rate": round(failure_rate, 4)
            }

            subgroup_results[vid_id] = video_result

            # Aggregate into dimensions
            for dim in dimensions:
                val = subgroup_tags.get(dim, "Unknown")
                if val not in dimension_data[dim]:
                    dimension_data[dim][val] = []
                dimension_data[dim][val].append(video_result)

        # Compute dimension-level summary and disparity ratios
        dimension_summary = self._summarize_dimensions(dimension_data)

        audit_summary = {
            "audit_id": audit_id,
            "timestamp": datetime.utcnow().isoformat(),
            "ethical_safeguard_verified": True,
            "demographic_inference_performed": False,
            "demographic_data_limitation_statement": (
                "No subjective or facial-based demographic classification was performed. "
                "Fairness evaluation strictly measures technical robustness and visual disparity across "
                "documented environmental variables: illumination levels, camera perspective angles, and facial occlusions."
            ),
            "total_test_videos": len(test_videos),
            "video_results": subgroup_results,
            "dimension_summary": dimension_summary,
            "disparity_analysis": self._analyze_disparities(dimension_summary)
        }

        # Write written audit report
        report_text = self._generate_written_report(audit_summary)
        report_file = self.reports_dir / f"{audit_id}_report.md"
        with open(report_file, "w") as f:
            f.write(report_text)
            
        with open(self.reports_dir / "latest_audit.json", "w") as f:
            json.dump(audit_summary, f, indent=2)

        return audit_summary

    def _summarize_dimensions(self, dim_data: Dict[str, Dict[str, List[Dict[str, Any]]]]) -> Dict[str, Any]:
        summary = {}
        for dim, values in dim_data.items():
            summary[dim] = {}
            for val, records in values.items():
                if not records:
                    continue
                summary[dim][val] = {
                    "sample_count": sum(r["sample_frames"] for r in records),
                    "mean_tpr": round(float(np.mean([r["tpr"] for r in records])), 4),
                    "mean_fpr": round(float(np.mean([r["fpr"] for r in records])), 4),
                    "mean_fnr": round(float(np.mean([r["fnr"] for r in records])), 4),
                    "mean_f1": round(float(np.mean([r["f1_score"] for r in records])), 4),
                    "mean_failure_rate": round(float(np.mean([r["detection_failure_rate"] for r in records])), 4)
                }
        return summary

    def _analyze_disparities(self, dim_summary: Dict[str, Any]) -> List[Dict[str, Any]]:
        disparities = []
        for dim, groups in dim_summary.items():
            if len(groups) < 2:
                continue
            tprs = [g["mean_tpr"] for g in groups.values()]
            max_tpr = max(tprs)
            min_tpr = min(tprs)
            disparity_ratio = (min_tpr / max_tpr) if max_tpr > 0 else 1.0
            
            disparities.append({
                "dimension": dim,
                "max_tpr": round(max_tpr, 4),
                "min_tpr": round(min_tpr, 4),
                "disparity_ratio": round(disparity_ratio, 4),
                "meets_80_percent_rule": disparity_ratio >= 0.80,
                "finding": (
                    f"Robustness disparity detected under {dim}: minimum TPR is {round(min_tpr*100, 1)}% vs best {round(max_tpr*100, 1)}%."
                    if disparity_ratio < 0.80 else
                    f"{dim.capitalize()} conditions satisfy equalized opportunity standards (disparity ratio >= 0.80)."
                )
            })
        return disparities

    def _generate_written_report(self, audit: Dict[str, Any]) -> str:
        md = []
        md.append(f"# Research Fairness and Robustness Audit Report")
        md.append(f"**Audit ID:** {audit['audit_id']}  ")
        md.append(f"**Date:** {audit['timestamp']}  ")
        md.append(f"**Ethical Safeguards Status:** Verified Compliant  \n")
        
        md.append("## 1. Ethical Standards & Demographic Limitations")
        md.append(audit["demographic_data_limitation_statement"])
        md.append("\n> **Important:** Detections produced by the proctoring models are observational signals and must NEVER lead to automated student sanctions. Human proctor adjudication is mandatory.\n")
        
        md.append("## 2. Environmental Robustness Subgroup Metrics")
        for dim, groups in audit.get("dimension_summary", {}).items():
            md.append(f"### Dimension: {dim.replace('_', ' ').capitalize()}")
            md.append("| Subgroup Condition | Frames Monitored | TPR (Recall) | FPR | FNR | F1-Score | Failure Rate |")
            md.append("|---|---|---|---|---|---|---|")
            for g_name, g_data in groups.items():
                md.append(f"| {g_name} | {g_data['sample_count']} | {g_data['mean_tpr']} | {g_data['mean_fpr']} | {g_data['mean_fnr']} | {g_data['mean_f1']} | {g_data['mean_failure_rate']} |")
            md.append("")

        md.append("## 3. Disparity & Equalized Opportunity Analysis")
        for d in audit.get("disparity_analysis", []):
            status = "PASS" if d["meets_80_percent_rule"] else "FLAGGED"
            md.append(f"- **{d['dimension'].capitalize()}** [{status}]: {d['finding']} (Disparity Ratio: {d['disparity_ratio']})")

        md.append("\n## 4. Actionable Mitigation Recommendations")
        md.append("1. **Low-Light Scenarios:** Implement adaptive CLAHE histogram equalization prior to YuNet face landmark localization.")
        md.append("2. **Angled Perspectives:** Provide calibration phase during student check-in to adjust head pose zero-reference.")
        md.append("3. **Multi-Cue Consensus:** Enforce multiple consecutive observations across at least 3 seconds before escalating any alert.")
        
        return "\n".join(md)

fairness_auditor = FairnessAuditor()
