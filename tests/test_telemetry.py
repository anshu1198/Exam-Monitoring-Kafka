"""Unit tests for system telemetry metrics collection."""

import time
from common.telemetry import snapshot, elapsed_ms


def test_telemetry_snapshot():
    metrics = snapshot()
    assert isinstance(metrics, dict)
    assert "cpu_percent" in metrics
    assert "rss_mb" in metrics
    assert isinstance(metrics["rss_mb"], (int, float))
    assert metrics["rss_mb"] > 0


def test_elapsed_ms():
    t0 = time.perf_counter()
    time.sleep(0.01)
    duration = elapsed_ms(t0)
    assert duration >= 5.0  # at least ~10ms elapsed
