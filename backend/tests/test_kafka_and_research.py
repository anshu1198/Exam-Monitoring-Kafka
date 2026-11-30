import pytest
import numpy as np
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from app.kafka.producer import kafka_producer, TOPIC_MONITORING_EVENTS, TOPIC_VIDEO_FEATURES, TOPIC_ALERTS
from app.kafka.consumers import kafka_consumer
from app.kafka.manager import kafka_manager
from app.computer_vision.on_device_extractor import OnDeviceFeatureExtractor
from app.datasets.adapter import ExamDatasetAdapter
from app.benchmarking.runner import benchmark_engine
from app.fairness.audit import fairness_auditor

client = TestClient(app)

def test_kafka_producer_and_consumer_resilience():
    # Test publishing structured event
    test_event = {
        "event_type": "MULTIPLE_PERSONS_DETECTED",
        "session_id": 101,
        "student_track_id": 5,
        "confidence": 0.92,
        "video_timestamp": 12.4
    }
    res = kafka_producer.publish_event(TOPIC_MONITORING_EVENTS, test_event)
    assert res["status"] in ["published", "failed"]
    assert "event_id" in res
    assert res["latency_ms"] >= 0.0

    # Verify consumer processing and ethical alert generation
    kafka_consumer.start()
    try:
        kafka_consumer._process_message(TOPIC_MONITORING_EVENTS, res.get("event", test_event))
        stats = kafka_consumer.get_stats()
        assert stats["messages_consumed"] > 0
    finally:
        kafka_consumer.stop()
    
    # Test Kafka cluster status manager
    status = kafka_manager.get_cluster_status()
    assert "broker_status" in status
    assert len(status["topics"]) >= 6

def test_on_device_feature_extractor():
    extractor = OnDeviceFeatureExtractor(mode="ON_DEVICE")
    dummy_frame = np.ones((480, 640, 3), dtype=np.uint8) * 200
    
    features = extractor.extract_frame_features(dummy_frame, frame_idx=1, video_timestamp=0.033)
    assert "session_id" in features
    assert "extraction_latency_ms" in features
    assert "network_metrics" in features
    # Compression/bandwidth saving vs raw uncompressed video
    assert features["network_metrics"]["bandwidth_reduction_pct"] > 50.0
    assert "resource_metrics" in features
    assert features["resource_metrics"]["memory_mb"] > 0

def test_dataset_adapter():
    adapter = ExamDatasetAdapter()
    manifest = adapter.load_manifest()
    assert "dataset_name" in manifest
    assert "subgroups" in manifest
    assert "lighting" in manifest["subgroups"]
    assert "camera_angle" in manifest["subgroups"]
    
    test_videos = adapter.get_test_videos()
    assert len(test_videos) > 0
    
    # Stream test frames
    stream = adapter.stream_video_frames(test_videos[0], max_frames=5)
    frames_counted = 0
    for idx, ts, f, gt in stream:
        frames_counted += 1
        assert f.shape[0] > 0
    assert frames_counted == 5

def test_benchmarking_engine_execution():
    # Fast 15-frame run across Pipeline A, B, and C
    comparison = benchmark_engine.run_comparison_benchmark(max_frames_per_video=15, iterations=1)
    assert "experiment_id" in comparison
    assert "pipelines" in comparison
    assert "pipeline_a_direct" in comparison["pipelines"]
    assert "pipeline_b_kafka" in comparison["pipelines"]
    assert "pipeline_c_ondevice" in comparison["pipelines"]
    
    p_c = comparison["pipelines"]["pipeline_c_ondevice"]
    assert p_c["fps"] > 0.0
    assert p_c["mean_latency_ms"] >= 0.0
    assert "accuracy" in p_c
    assert "summary" in comparison
    assert "recommended_pipeline" in comparison["summary"]

def test_fairness_and_robustness_audit():
    audit = fairness_auditor.run_fairness_audit(max_frames_per_video=15)
    assert "audit_id" in audit
    assert audit["ethical_safeguard_verified"] is True
    assert audit["demographic_inference_performed"] is False
    assert "dimension_summary" in audit
    assert "lighting" in audit["dimension_summary"]
    assert "disparity_analysis" in audit

def test_api_endpoints():
    # Kafka endpoints
    k_res = client.get(f"{settings.API_V1_STR}/kafka/status")
    assert k_res.status_code == 200
    assert "broker_status" in k_res.json()

    topics_res = client.get(f"{settings.API_V1_STR}/kafka/topics")
    assert topics_res.status_code == 200
    assert topics_res.json()["total_topics"] >= 6

    # Dataset endpoints
    ds_res = client.get(f"{settings.API_V1_STR}/datasets/info")
    assert ds_res.status_code == 200
    assert "dataset_name" in ds_res.json()

    # Benchmark endpoints
    bench_res = client.get(f"{settings.API_V1_STR}/benchmarks/latest")
    assert bench_res.status_code == 200
    assert "pipelines" in bench_res.json()

    # Fairness endpoints
    fair_res = client.get(f"{settings.API_V1_STR}/fairness/latest")
    assert fair_res.status_code == 200
    assert "dimension_summary" in fair_res.json()
