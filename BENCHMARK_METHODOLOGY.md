# BENCHMARK METHODOLOGY & EXPERIMENTAL RIGOR

## 1. Experimental Philosophy
This research project avoids subjective or unverified claims. The benchmark tests the null hypothesis that adding Apache Kafka introduces latency overhead without providing system-level benefits.

By evaluating **Pipeline A (Direct Baseline)**, **Pipeline B (Kafka-Based Server)**, and **Pipeline C (On-Device Edge Feature Extraction + Kafka Stream)**, we isolate:
1. Pure computational inference latency vs network transmission latency.
2. The impact of streaming structured metadata versus raw video streams.
3. Fault tolerance and downstream consumer isolation under bursty event traffic.

---

## 2. Experimental Controls
All pipelines are evaluated under identical conditions:
- **Identical Input Stream:** `ExamDatasetAdapter.stream_video_frames()` feeds the exact same frame sequence, resolution (640x480), and ground-truth annotations to all pipelines.
- **Identical Model Weights:** YOLOv8n, YuNet ONNX, SFace ONNX.
- **Hardware Isolation:** Execution runs on identical CPU, RAM, and disk storage configurations.
- **Statistical Aggregation:** Multi-run repeated iterations computing:
  - Mean ($\mu$)
  - Standard Deviation ($\sigma$)
  - P50 (Median), P95, and P99 latency percentiles
  - 95% Confidence Intervals

---

## 3. Evaluation Metric Definitions

### A. Performance Metrics
- **Mean Latency:** Average time (ms) to ingest, extract, route, and acknowledge an event.
- **P95 / P99 Latency:** 95th and 99th percentile response time, characterizing worst-case latency spikes.
- **Effective FPS:** Number of video frames processed per elapsed real-world second.
- **Throughput:** Number of monitoring events published and persisted per second.

### B. Accuracy Metrics
- **True Positive Rate (Recall / TPR):** $\text{TPR} = \frac{\text{TP}}{\text{TP} + \text{FN}}$
- **False Positive Rate (FPR):** $\text{FPR} = \frac{\text{FP}}{\text{FP} + \text{TN}}$
- **Precision:** $\text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP}}$
- **F1-Score:** $\text{F1} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$

### C. Resource Metrics
- **CPU Utilization (%):** Monitored via non-blocking `psutil.cpu_percent()`.
- **Peak Memory (MB):** Resident Set Size (RSS) memory ceiling.
- **Data Transferred (KB):** Raw frame bandwidth (bytes/frame) versus Kafka compact JSON metadata payload.

### D. Financial & Compute Cost Metrics
- **Measured CPU Seconds:** Total clock time utilized by processing engines.
- **Cost per 1,000 Events ($):** Estimated cloud hosting cost calculated against industry benchmarks (AWS c6g.large compute rate: ~$0.0012/min, Kafka MSK/Confluent tier: ~$0.0015/1,000 events).
