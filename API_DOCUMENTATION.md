# API DOCUMENTATION: REAL-TIME EXAM MONITORING & KAFKA ENGINE

## Base URL
- **Local Development Backend:** `http://localhost:8000/api/v1`
- **Swagger Interactive Documentation:** `http://localhost:8000/docs`
- **OpenAPI Schema:** `http://localhost:8000/openapi.json`

---

## 1. Apache Kafka Telemetry Endpoints

### `GET /api/v1/kafka/status`
Returns real-time Kafka cluster health, driver connection status, and topic metrics.
**Sample Response:**
```json
{
  "broker_status": "ONLINE",
  "is_connected": true,
  "bootstrap_servers": "localhost:9092",
  "client_type": "confluent",
  "total_messages_processed": 1420,
  "producer": {
    "messages_sent": 710,
    "avg_latency_ms": 1.45,
    "dead_letter_count": 0
  },
  "consumer": {
    "messages_consumed": 710,
    "avg_processing_latency_ms": 0.85
  },
  "topics": [
    {"name": "exam.video.features", "partitions": 3, "produced_count": 250, "consumed_count": 250, "lag": 0},
    {"name": "exam.monitoring.events", "partitions": 3, "produced_count": 320, "consumed_count": 320, "lag": 0},
    {"name": "exam.alerts", "partitions": 3, "produced_count": 15, "consumed_count": 15, "lag": 0}
  ]
}
```

### `GET /api/v1/kafka/topics`
Lists configured topics with partition counts.

### `GET /api/v1/kafka/dead-letters`
Inspects unrecovered or failed messages diverted to the Dead-Letter Queue.

### `GET /api/v1/kafka/alerts`
Returns recent alerts emitted onto `exam.alerts`.

---

## 2. Reproducible Benchmarking Engine Endpoints

### `POST /api/v1/benchmarks/run`
Triggers an automated multi-pipeline benchmark comparing Pipeline A, B, and C under identical conditions.
**Query Parameters:**
- `max_frames` (integer, default 35): Number of frames processed per video clip.
- `iterations` (integer, default 1): Number of repeated evaluation rounds.

**Sample Response:**
```json
{
  "status": "success",
  "message": "Comparative benchmark completed successfully.",
  "data": {
    "experiment_id": "EXP-20261124-213000",
    "pipelines": {
      "pipeline_a_direct": {"fps": 26.5, "mean_latency_ms": 37.7, "p95_latency_ms": 46.2, "f1_score": 0.88},
      "pipeline_b_kafka": {"fps": 25.1, "mean_latency_ms": 39.8, "p95_latency_ms": 49.1, "f1_score": 0.88},
      "pipeline_c_ondevice": {"fps": 28.2, "mean_latency_ms": 35.4, "p95_latency_ms": 42.0, "f1_score": 0.89}
    },
    "summary": {
      "recommended_pipeline": "Pipeline C (On-Device CV + Kafka)",
      "scientific_conclusion": "Pipeline C achieves 98% bandwidth reduction..."
    }
  }
}
```

### `GET /api/v1/benchmarks/latest`
Returns the most recent benchmark comparison results.

### `GET /api/v1/benchmarks/export/{experiment_id}/csv`
Downloads raw benchmark metrics formatted as a CSV spreadsheet.

### `GET /api/v1/benchmarks/export/{experiment_id}/json`
Downloads full machine-readable JSON experiment records.

---

## 3. Bias and Fairness Audit Endpoints

### `POST /api/v1/fairness/audit`
Executes subgroup and environmental robustness evaluation.
**Query Parameters:**
- `max_frames` (integer, default 30): Frame sample count per condition.

### `GET /api/v1/fairness/latest`
Returns the latest subgroup audit metrics, disparity ratios, and 80% rule compliance.

### `GET /api/v1/fairness/report/{audit_id}`
Returns the comprehensive written markdown fairness audit report.

---

## 4. Dataset Integration Endpoints

### `GET /api/v1/datasets/info`
Returns dataset manifest, taxonomy, and evaluation split metadata.

### `GET /api/v1/datasets/videos`
Lists all benchmark evaluation video assets and annotations.
