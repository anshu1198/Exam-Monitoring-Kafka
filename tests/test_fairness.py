"""Unit tests for fairness and bias audit engine."""

from pathlib import Path
import pandas as pd
from fairlearn.metrics import MetricFrame, false_positive_rate, false_negative_rate
from sklearn.metrics import accuracy_score

ROOT = Path(__file__).resolve().parents[1]


def test_fairness_metric_frame_smoke_test():
    smoke_csv = ROOT / "datasets" / "audit" / "synthetic_fairness_smoke_test.csv"
    assert smoke_csv.exists(), "Synthetic fairness smoke test file must exist"

    df = pd.read_csv(smoke_csv)
    assert "evaluation_condition" in df.columns
    assert "actual_label" in df.columns
    assert "predicted_label" in df.columns

    frame = MetricFrame(
        metrics={
            "accuracy": accuracy_score,
            "false_positive_rate": false_positive_rate,
            "false_negative_rate": false_negative_rate
        },
        y_true=df["actual_label"],
        y_pred=df["predicted_label"],
        sensitive_features=df["evaluation_condition"]
    )

    by_group = frame.by_group
    assert "standard_light" in by_group.index
    assert "dim_light" in by_group.index

    diff = frame.difference()
    assert "accuracy" in diff
    assert "false_positive_rate" in diff
    assert "false_negative_rate" in diff
