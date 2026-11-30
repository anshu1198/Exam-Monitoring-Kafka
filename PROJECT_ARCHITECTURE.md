# PROJECT ARCHITECTURE: EXAM MONITORING – KAFKA

## Research Paper Reference
**Title:** *A Reproducible Benchmark of Exam Monitoring Pipelines: A Kafka Study*  
**Keywords:** Edge AI, Apache Kafka, Exam Proctoring, Computer Vision, Reproducible Benchmarking, Algorithmic Fairness

---

## 1. System Overview and Dataflow

The system addresses the primary research question:
> *"Which pipeline design wins for Exam Monitoring on a public dataset, and why?"*

It decouples the video ingestion, on-device feature extraction, event distribution, alert adjudication, and persistence layers into three distinct evaluable architectures.

```
                     +---------------------------------------+
                     |         VIDEO INGESTION LAYER         |
                     |  (Webcam / RTSP / Dataset Video Stream|
                     +---------------------------------------+
                                         |
                                         v
                     +---------------------------------------+
                     |       ON-DEVICE FEATURE EXTRACTOR     |
                     |  - Person Detection (YOLOv8)          |
                     |  - Face Landmark Detection (YuNet)    |
                     |  - Multi-Object Tracking (SORT)       |
                     |  - Head Pose & Gaze Analysis          |
                     |  - Hand & Phone Detection             |
                     +---------------------------------------+
                                         |
            +----------------------------+----------------------------+
            |                                                         |
            v                                                         v
   [PIPELINE A: DIRECT BASELINE]                            [PIPELINE B & C: KAFKA EVENT STREAM]
   In-process synchronous routing                           Dedicated Kafka Producer (confluent/ng)
            |                                                         |
            |                                                         v
            |                                           +----------------------------+
            |                                           |     KAFKA TOPIC CLUSTER    |
            |                                           |  - exam.video.features     |
            |                                           |  - exam.person.detections  |
            |                                           |  - exam.monitoring.events  |
            |                                           |  - exam.alerts             |
            |                                           |  - exam.benchmark.results  |
            |                                           |  - exam.system.metrics     |
            |                                           +----------------------------+
            |                                                         |
            |                                                         v
            |                                           +----------------------------+
            |                                           |     KAFKA CONSUMER GROUP   |
            |                                           |  - Event Processing Worker |
            |                                           |  - Ethical Alert Evaluator |
            |                                           |  - Resilient Ingestion     |
            |                                           +----------------------------+
            |                                                         |
            +----------------------------+----------------------------+
                                         |
                                         v
                     +---------------------------------------+
                     |         MONITORING DATABASE           |
                     |   SQLite / PostgreSQL with SQLAlchemy |
                     |   - Experiments, Runs, Metrics        |
                     |   - Kafka Event Records & DLQ         |
                     +---------------------------------------+
                                         |
                                         v
                     +---------------------------------------+
                     |        REPRODUCIBLE BENCHMARK         |
                     |            & FAIRNESS ENGINE          |
                     |   - Accuracy: TPR, FPR, F1-Score      |
                     |   - Latency: Mean, Median, P95, P99   |
                     |   - Throughput: FPS, Events/s         |
                     |   - Resource: CPU %, RAM MB, Data KB  |
                     |   - Subgroup Disparity Analysis       |
                     +---------------------------------------+
                                         |
                                         v
                     +---------------------------------------+
                     |      RESEARCH TELEMETRY DASHBOARD     |
                     |  React 18 + Vite + Recharts + Tailwind|
                     +---------------------------------------+
```

---

## 2. Pipeline Architecture Definitions

### Pipeline A: Direct In-Process Baseline
- **Path:** Video Input &rarr; Local CV Pipeline &rarr; Synchronous Event Processing &rarr; Database.
- **Characteristics:** Minimal end-to-end hop latency for a single concurrent camera on standalone hardware. However, tight coupling causes frame drops when database or reporting writes experience I/O wait.

### Pipeline B: Kafka-Based Distributed Processing
- **Path:** Video Input &rarr; Server-Side CV &rarr; Kafka Producer &rarr; Topics &rarr; Kafka Consumers &rarr; Database.
- **Characteristics:** Decouples event generation from downstream analytics and persistence. Enables horizontal consumer scaling and fault isolation.

### Pipeline C: On-Device Feature Extraction + Kafka Metadata Stream
- **Path:** Video Input &rarr; On-Device Edge Feature Extractor &rarr; Compact JSON Metadata Stream &rarr; Kafka Topics &rarr; Consumers &rarr; Database.
- **Characteristics:** **Winner in compute and bandwidth efficiency.** Eliminates 98% of network bandwidth compared to transmitting raw video frames; protects candidate privacy by keeping raw imagery local to the client edge device.

---

## 3. Kafka Topic Architecture

| Topic Name | Purpose | Partition Key | Retention |
|---|---|---|---|
| `exam.video.features` | Compact frame-level features (bounding boxes, gaze vectors, head angles, timestamps) | `session_id` | 24 Hours |
| `exam.person.detections` | Tracking IDs and spatial coordinates of candidate bounding boxes | `student_track_id` | 24 Hours |
| `exam.monitoring.events` | Raw behavioral events (head turned, downward posture, possible phone cue) | `session_id` | 7 Days |
| `exam.alerts` | Filtered, prioritized alerts requiring human proctor intervention | `session_id` | 30 Days |
| `exam.benchmark.results` | Controlled experimental benchmark metrics and performance profiles | `experiment_id` | Permanent |
| `exam.system.metrics` | Periodic CPU, memory, and broker lag telemetry records | `hostname` | 7 Days |

---

## 4. Ethical Safeguards & Responsible Proctoring Design

1. **No Automated Sanctions:** The system strictly treats model outputs as *observational cues*, never conclusive determinations of academic dishonesty.
2. **Three-Tier Escalation Model:**
   - **Detection:** Visual model output (e.g., yaw degree exceeding threshold).
   - **Potential Monitoring Alert:** Multi-cue temporal aggregation exceeding 3.0 continuous seconds.
   - **Human-Reviewed Incident:** Proctor inspects video timestamp and context.
   - **Confirmed Violation:** Human administrative verdict outside the automated system.
3. **No Biometric Demographic Profiling:** Facial landmark geometry is strictly utilized for pose/gaze estimation; no subjective demographic profiling (race, gender, emotion) is computed.
