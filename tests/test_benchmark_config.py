"""Unit tests validating benchmark and cost configuration files."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_benchmark_config_json():
    p = ROOT / "config" / "benchmark.json"
    assert p.exists()
    cfg = json.loads(p.read_text(encoding="utf-8"))
    assert cfg["target_column"] == "label"
    assert "dataset_path" in cfg
    assert "classifier" in cfg
    assert "kafka_bootstrap_servers" in cfg
    assert "events_topic" in cfg


def test_cost_rates_json():
    p = ROOT / "config" / "cost_rates.json"
    assert p.exists()
    cfg = json.loads(p.read_text(encoding="utf-8"))
    assert "cpu_core_hour_rate" in cfg
    assert "memory_gb_hour_rate" in cfg
    assert "currency" in cfg
