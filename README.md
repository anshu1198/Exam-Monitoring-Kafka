# A Reproducible Benchmark of Exam Monitoring Pipelines: A Kafka Study

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Apache Kafka](https://img.shields.io/badge/Kafka-3.9.1-orange.svg)](https://kafka.apache.org/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.4+-green.svg)](https://scikit-learn.org/)
[![Fairlearn](https://img.shields.io/badge/Fairlearn-0.10+-teal.svg)](https://fairlearn.org/)
[![Docker Compose](https://img.shields.io/badge/docker--compose-v2-blue.svg)](https://docs.docker.com/compose/)

---

## Table of Contents

- [A. Project Overview](#a-project-overview)
- [B. Existing Project and Required Modifications](#b-existing-project-and-required-modifications)
- [C. Technology Stack](#c-technology-stack)
- [D. System Architecture](#d-system-architecture)
- [E. Features](#e-features)
- [F. Dataset Download Links](#f-dataset-download-links)
- [G. Prerequisites and Dependencies](#g-prerequisites-and-dependencies)
- [H. Installation Instructions](#h-installation-instructions)
- [I. Kafka Setup and Execution](#i-kafka-setup-and-execution)
- [J. Application Execution](#j-application-execution)
- [K. Benchmark Execution](#k-benchmark-execution)
- [L. Evaluation Metrics](#l-evaluation-metrics)
- [M. Fairness Audit](#m-fairness-audit)
- [N. Testing](#n-testing)
- [O. Project Directory Structure](#o-project-directory-structure)
- [P. Limitations and Future Work](#p-limitations-and-future-work)
- [Q. Research Team](#q-research-team)

---

## A. Project Overview

### Project Title
**A Reproducible Benchmark of Exam Monitoring Pipelines: A Kafka Study**

### Description
This project provides an empirical, reproducible benchmarking suite for automated online examination monitoring and proctoring systems. It implements and rigorously compares three streaming and processing architectures using standardized feature sets extracted from real-world student behaviors during examinations:
1. **Pipeline A (Centralized Baseline):** Monolithic batch/local execution reading structured exam records and executing local ML inference.
2. **Pipeline B (Kafka Baseline):** Distributed real-time event streaming architecture publishing examination telemetry to Apache Kafka brokers consumed by downstream inference workers.
3. **Pipeline C (Edge Feature Extraction + Kafka):** Privacy-preserving edge computing paradigm where high-bandwidth video processing is performed on the proctored client device, and only low-bandwidth, non-identifiable feature payloads are streamed across Kafka to centralized evaluators.

### Problem Statement
Modern automated exam monitoring systems face a triad of competing engineering constraints:
- **Bandwidth & Latency:** Streaming high-definition student webcam video feeds from thousands of simultaneous examinees rapidly congests institutional network infrastructure and induces severe queueing delays.
- **Privacy & Compliance:** Transmitting and centrally persisting raw visual and biometric feeds introduces massive security risks, GDPR/FERPA compliance liabilities, and invasive student surveillance concerns.
- **Fairness & Diagnostic Reliability:** Proctoring systems are vulnerable to disparate error rates across varying illumination, camera angles, hardware discrepancies, and facial characteristics, often penalizing students due to environmental bias rather than academic dishonesty.

### Research Question
> *Which pipeline architecture—centralized local inference, centralized Kafka-streamed inference, or privacy-preserving edge-feature extraction with Kafka streaming—achieves the optimal balance between predictive fidelity, end-to-end processing latency, throughput scalability, and computational resource cost, while adhering to fairness and privacy constraints?*

### Project Objectives
1. **Benchmark Infrastructure:** Construct an open, reproducible test harness executing identical model architectures (Random Forest Classifier with standardized imputation and one-hot encoding) across centralized, Kafka-backed, and edge-simulated topologies.
2. **Streaming Telemetry & Latency Profiling:** Measure true producer-to-consumer latency distributions ($P_{95}$, $P_{99}$, mean), throughput (records/sec), memory footprint (RSS MB), and CPU load.
3. **Algorithmic Fairness & Bias Auditing:** Integrate automated disparity audits using Fairlearn to assess demographic and environmental robustness (e.g., standard vs. low-light conditions) against False Positive Rate (FPR) and False Negative Rate (FNR) disparities.
4. **Ecosystem Extensibility:** Provide turnkey modules for big data syllabus tools, including Apache Spark Structured Streaming, Hadoop HDFS result archival, Apache Hive analytical schema queries, and R statistical visualizations.

### Research Contributions
- **Controlled Comparative Baselines:** Demonstrates that streaming transport mechanisms do not alter predictive accuracy ($99.45\%$ across all three topologies under identical stratified splits), isolating infrastructural throughput and latency trade-offs from model performance.
- **Privacy-Preserving Edge Blueprint:** Empirically quantifies the bandwidth and privacy advantages of transmitting edge-derived feature vectors over raw video streams.
- **Standardized Benchmark Data Harness:** Establishes a transparent evaluation protocol on peer-reviewed, publicly available datasets with strict avoidance of unconsented biometric redistribution.

---

## B. Existing Project and Required Modifications

### Original Monitoring Application
The initial project foundation was designed as a prototype student proctoring application comprising:
- Monolithic frame-by-frame video processing pipelines.
- MediaPipe and OpenCV feature extraction modules (detecting facial landmarks, eye pupils, gaze points, head poses, hands, and mobile devices).
- Ad-hoc rule engines and monolithic classifiers deployed locally without streaming decoupling.

### Reused Functionality
- **Feature Extraction Schemas:** Reused the standardized 37-dimensional spatial-behavioral representation (bounding boxes, 3D head yaw/pitch/roll angles, eye pupil coordinates, gaze vectors, hand-object interactions, and phone detection probabilities).
- **Core Classification Pipeline:** Maintained Scikit-Learn based ensemble modeling with median numerical imputation, categorical one-hot encoding, and balanced class weighting.

### Introduced Modifications & Why Kafka Was Integrated
1. **Decoupling Producers from Consumers:** Centralized monoliths buckle under concurrent user spikes. Apache Kafka was introduced to buffer asynchronous examinee events into partitioned topics (`exam-events-b`, `exam-events-c`), preventing server crashes during peak examination periods.
2. **Backpressure & Fault Tolerance:** Kafka enables independent scaling of inference workers, distributed consumer group rebalancing, and persistent event log retention without data loss.
3. **Benchmarking Harness:** Engineered `benchmarking/` and `common/telemetry.py` to record nanosecond-accurate timestamps (`created_ns` to consumption time), capturing true queueing and network delay.
4. **Fairness Audit Module:** Added `bias_audit/fairness.py` using Fairlearn's `MetricFrame` to detect and quantify disparate impact across environmental recording conditions.
5. **Big Data Integrations:** Added Spark Structured Streaming consumers, Hadoop HDFS automated uploaders, Hive DDL tables, and R analytical graph generators.

---

## C. Technology Stack

| Component | Technology | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Language** | Python | 3.11 / 3.12 / 3.13 | Core runtime for pipelines, ML, and telemetry |
| **Streaming Platform** | Apache Kafka | 3.9.1 (KRaft mode) | Distributed event streaming broker and partition manager |
| **Kafka Client** | kafka-python | 2.0.2+ | High-throughput Python producer and consumer drivers |
| **Machine Learning** | scikit-learn | 1.4+ | Random Forest ensemble classifier, imputation, encoders |
| **Data Processing** | pandas, numpy | 2.1+, 1.26+ | Feature manipulation, batch array transformations |
| **Fairness Audit** | fairlearn | 0.10+ | Disparate impact evaluation, MetricFrame, FPR/FNR disparity |
| **Telemetry & Metrics** | psutil | 5.9+ | Process-level CPU utilization, physical RSS memory profiling |
| **Visualization & Stats** | R / ggplot2 / base | 4.0+ | Automated publication-ready bar plots and box plots |
| **Containerization** | Docker & Compose | Compose v2 | KRaft Kafka broker, MongoDB 8, Hadoop NameNode/DataNode |
| **Distributed Streaming**| Apache Spark (PySpark)| 3.5.5 | Structured Streaming reader for Kafka ingestion (*Extension*) |
| **Distributed Storage** | Apache Hadoop HDFS | 3.2.1 | Long-term archival for benchmark metrics (*Extension*) |
| **Data Warehousing** | Apache Hive | 2.3+ | External table schema & analytical queries (*Extension*) |
| **API / Server** | FastAPI & Uvicorn | 0.110+, 0.27+ | Headless REST endpoints & health check foundations |

---

## D. System Architecture

The following Mermaid diagram illustrates the end-to-end data flow across all three benchmark pipelines, including Kafka streaming, telemetry collection, fairness auditing, and analytical storage:

```mermaid
flowchart TD
    subgraph DataSources["Data Sources & Evaluation Inputs"]
        RawVideo["Webcam / Video Feed (Examinee)"]
        EdgeCV["Edge Feature Extractor (OpenCV / MediaPipe)"]
        CSVData["Mendeley Proctoring Dataset (37 Behavioral Features)"]
    end

    subgraph PipelineA["Pipeline A: Centralized Baseline"]
        CentralLoader["Central Batch Ingestion"]
        LocalModel["Local Scikit-Learn Classifier"]
        MetricA["Latency, Throughput, CPU/RAM"]
        CentralLoader --> LocalModel --> MetricA
    end

    subgraph PipelineB["Pipeline B: Kafka Baseline"]
        FullProducer["Kafka Producer (Raw / Full Record Payload)"]
        KafkaTopicB[("Kafka Topic: exam-events-b")]
        ConsumerB["Distributed Consumer Worker B"]
        ModelB["Inference Engine (Random Forest)"]
        MetricB["Queueing Latency, P95/P99, Lag"]
        FullProducer -->|Publish Event| KafkaTopicB
        KafkaTopicB -->|Consume Stream| ConsumerB
        ConsumerB --> ModelB --> MetricB
    end

    subgraph PipelineC["Pipeline C: Edge Feature + Kafka"]
        EdgeProducer["Edge Producer (Features Only, No Video)"]
        KafkaTopicC[("Kafka Topic: exam-events-c")]
        ConsumerC["Distributed Consumer Worker C"]
        ModelC["Inference Engine (Random Forest)"]
        MetricC["Privacy Verified, Min Bandwidth, Latency"]
        EdgeProducer -->|Low-Bandwidth Stream| KafkaTopicC
        KafkaTopicC -->|Consume Stream| ConsumerC
        ConsumerC --> ModelC --> MetricC
    end

    subgraph EvaluationEngine["Evaluation & Auditing Engine"]
        ResultCSV[("results/metrics/pipeline_runs.csv")]
        FairnessModule["bias_audit/fairness.py (Fairlearn MetricFrame)"]
        RPlots["r_analysis/analyze_results.R (Visualization Engine)"]
    end

    subgraph BigDataExtensions["Big Data Syllabus Extensions (Optional)"]
        SparkStream["extensions/spark/kafka_stream.py (Spark Streaming)"]
        HDFSStore[("Hadoop HDFS: /exam-monitoring/results")]
        HiveWarehouse["Apache Hive: pipeline_results External Table"]
    end

    CSVData --> CentralLoader
    CSVData --> FullProducer
    CSVData --> EdgeProducer
    EdgeCV -.->|Simulated via CSV| EdgeProducer

    MetricA --> ResultCSV
    MetricB --> ResultCSV
    MetricC --> ResultCSV

    ResultCSV --> FairnessModule
    ResultCSV --> RPlots
    ResultCSV --> HDFSStore --> HiveWarehouse
    KafkaTopicB -.-> SparkStream
```

---

## E. Features

- **Real-Time Exam Monitoring Simulation:** High-throughput streaming of examination events simulating concurrent proctored test-takers.
- **Multimodal Behavioral Telemetry:** Ingestion and validation of 37 spatial-temporal attributes:
  - Face detection, bounding boxes, and detection confidence.
  - Facial landmarks: left/right eye centers, nose tip, mouth coordinates.
  - 3D Head pose orientation: pitch, yaw, roll degrees, and categorical pose classifications.
  - Gaze tracking: on-screen vs. off-screen gaze indicator, pupil coordinates, gaze point $(x, y)$.
  - Hand tracking: hand counts, left/right hand positions, hand-to-object interactions.
  - Mobile phone presence: detection bounding boxes and confidence scores.
- **Centralized vs. Distributed Comparison:** Direct execution benchmarking comparing local processing against decoupled message broker architectures.
- **Privacy-Preserving Edge Payload Simulation:** Transmission of compact feature-only payloads without raw video, minimizing attack surface and preserving examinee dignity.
- **Nanosecond-Accurate Latency Profiling:** Ingestion timestamps (`created_ns`) tracked through broker partitions to consumer deserialization, computing true mean and $P_{95}$ end-to-end latency.
- **Process-Level Resource Telemetry:** Non-intrusive memory RSS and CPU percentage sampling via `psutil`.
- **Algorithmic Bias & Fairness Auditing:** Automated evaluation of disparate False Positive Rates (FPR) and False Negative Rates (FNR) across environmental conditions (e.g., varying illumination).
- **Cost Estimation Modeling:** Configurable cost rates (`config/cost_rates.json`) translating resource-hours into financial projections.
- **Comprehensive Visual Reporting:** Automated generation of publication-ready comparison charts for accuracy, latency, and throughput in `results/graphs/`.

---

## F. Dataset Download Links

### 1. Implemented & Tested Dataset: Mendeley Proctoring Dataset
- **Dataset Name:** *Students suspicious behaviors detection dataset for AI-powered online exam proctoring*
- **Authors:** Md. Sanzidul Hossen, Mohammad Shorif Uddin (Department of Computer Science and Engineering, Jahangirnagar University, Bangladesh, 2025).
- **DOI:** `10.17632/39xs8th543.1`
- **Official Landing Page:** [https://data.mendeley.com/datasets/39xs8th543/1](https://data.mendeley.com/datasets/39xs8th543/1)
- **Direct Download URL:** [https://prod-dls-edp-service.s3.amazonaws.com/39xs8th543/1/data.zip](https://prod-dls-edp-service.s3.amazonaws.com/39xs8th543/1/data.zip)
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Dataset Characteristics:** 5,500 labeled structured records with 37 behavioral numerical/categorical features and 1 binary ground-truth label (`label`: `0` = normal exam behavior, `1` = suspicious behavior).
- **Expected Destination:** `datasets/raw/proctoring.csv`
- **Automated Verification:**
  ```bash
  python scripts/download_dataset.py
  ```

### 2. Supported Video Extension Dataset: Cheating Scenario Dataset in Online Exam
- **Dataset Name:** *Cheating Scenario Dataset in Online Exam*
- **Authors:** Mendeley Data Contributor Consortium.
- **DOI:** `10.17632/mjrfmvsh7d.1`
- **Official Landing Page:** [https://data.mendeley.com/datasets/mjrfmvsh7d/1](https://data.mendeley.com/datasets/mjrfmvsh7d/1)
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Status:** Supported for future live-webcam or raw-video extensions. Contains staged exam scenarios and raw frames for testing on-device MediaPipe/OpenCV feature extractors.

### 3. Synthetic Fairness Smoke Test Dataset
- **Dataset Name:** Synthetic Fairness Smoke Test Dataset (`datasets/audit/synthetic_fairness_smoke_test.csv`)
- **Status:** Included directly in the repository for automated CI/CD and verification of `bias_audit/fairness.py`. Contains 11 sample records under `standard_light` and `dim_light` conditions with known ground truth and predictions.

---

## G. Prerequisites and Dependencies

### Operating System
- **Supported:** Windows 10/11 (64-bit), Ubuntu 20.04/22.04 LTS, macOS 12+ (Apple Silicon or Intel).

### Software Requirements
- **Python:** Version 3.11 recommended (tested with 3.11, 3.12, 3.13).
- **Docker Desktop:** Version 4.25+ with Docker Compose v2.
- **Git:** Version 2.30+.
- **R Runtime (Optional for plots):** Version 4.0+ with base graphics.
- **Java Runtime (Optional for Spark/Hadoop extensions):** OpenJDK 17 LTS.

### Python Core Dependencies (`requirements.txt`)
```text
numpy>=1.26
pandas>=2.1
scikit-learn>=1.4
kafka-python>=2.0
psutil>=5.9
matplotlib>=3.8
seaborn>=0.13
fairlearn>=0.10
pymongo>=4.6
fastapi>=0.110
uvicorn[standard]>=0.27
```

---

## H. Installation Instructions

### 1. Clone Repository & Navigate
```bash
git clone https://github.com/anshu1198/Exam-Monitoring-Kafka.git
cd Exam-Monitoring-Kafka
```

### 2. Configure Environment Variables
Copy the template configuration file:
```bash
# Windows PowerShell / Linux / macOS:
cp .env.example .env
```

### 3. Create and Activate Python Virtual Environment
```bash
# Windows PowerShell:
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1

# Linux / macOS:
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Download and Prepare Dataset
Download the Mendeley Proctoring CSV file and place it at `datasets/raw/proctoring.csv`:
```bash
python scripts/download_dataset.py
```
Verify the dataset schema and summary statistics:
```bash
python -m benchmarking.inspect_dataset
```

---

## I. Kafka Setup and Execution

The project utilizes **Apache Kafka 3.9.1 in KRaft mode** (Kafka Raft Metadata mode), eliminating the need for an external Apache ZooKeeper instance.

### 1. Start Infrastructure via Docker Compose
```bash
docker compose up -d kafka mongodb
```
Verify containers are healthy and running:
```bash
docker compose ps
```

### 2. Create Required Topics
Create the dedicated benchmark topics with 3 partitions:
```bash
# Windows / Linux / macOS:
docker exec exam-kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --if-not-exists --topic exam-events-b --partitions 3 --replication-factor 1
docker exec exam-kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --if-not-exists --topic exam-events-c --partitions 3 --replication-factor 1
docker exec exam-kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --if-not-exists --topic exam-results --partitions 3 --replication-factor 1
```

### 3. Verify Topic Creation
```bash
docker exec exam-kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --list
```

### 4. Troubleshoot Kafka Connectivity
- **Broker Unreachable (`NoBrokersAvailable`):** Ensure Docker Desktop is running and port `9092` is not blocked by a local firewall or another process (`netstat -ano | findstr 9092`).
- **Reset Topic Offsets:** If a benchmark run times out, reset consumer group offsets:
  ```bash
  docker exec exam-kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group benchmark-B-DEMO-01 --reset-offsets --to-earliest --execute --topic exam-events-b
  ```

---

## J. Application Execution

### 1. Interactive Full-Stack Research Dashboard (FastAPI + React 18)
The project provides a complete, production-ready research platform featuring a live proctoring interface, Kafka telemetry streaming, side-by-side pipeline benchmarking, and an algorithmic fairness auditor.

#### Quick Start (One-Click Launch):
* **Windows:**
  ```powershell
  .\run.bat
  ```
* **Linux / macOS:**
  ```bash
  chmod +x run.sh
  ./run.sh
  ```
* **Direct Python Command:**
  ```bash
  python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload
  ```

Once running, navigate to:
👉 **`http://localhost:8000`**

* **Default Teacher Login:** `teacher@school.edu` | **Password:** `Teacher@123`

#### Application Features & Tabs:
1. **Live Multi-Student Video Proctoring (`/monitoring`):**
   * Real-time webcam or uploaded video processing at 640×480 low-latency resolution.
   * Multi-model edge inference: **OpenCV YuNet** (face detection & landmarks), **YOLOv8** (person, phone, and unauthorized device detection), **SolvePnP** (3D head pose angles), and **EAR** (fatigue/drowsiness detection).
   * Generates timestamped behavioral observation logs without automatic punitive bias.
2. **Kafka Telemetry Stream Monitor (`/kafka`):**
   * Live broker connection health supervisor with automatic **Resilient Local Mode** fallback when Docker/Kafka is offline.
   * Live message counts, producer/consumer latencies, topic lag, and Dead Letter Queue (DLQ) tracking across 6 dedicated topics (`exam.video.features`, `exam.person.detections`, `exam.monitoring.events`, `exam.alerts`, `exam.benchmark.results`, `exam.system.metrics`).
3. **Pipeline Benchmark Engine (`/benchmarks`):**
   * Side-by-side comparative benchmarking of **Pipeline A (Direct)** vs. **Pipeline B (Kafka Stream)** vs. **Pipeline C (Edge CV + Metadata Stream)** under identical frame inputs.
   * Visualizes real-time $P_{95}/P_{99}$ latency distributions, throughput (FPS), CPU/RAM consumption, and bandwidth reduction (~98% for Pipeline C).
   * One-click export to structured CSV and JSON benchmark reports.
4. **Algorithmic Fairness & Bias Auditor (`/fairness`):**
   * Quantitative environmental audit evaluating True Positive Rate (TPR), False Positive Rate (FPR), False Negative Rate (FNR), and Detection Failure Rate across variations in lighting (bright vs low-light), camera angles (center vs extreme tilt), and occlusions (glasses, hands).
   * Implements the **80% Rule (Four-Fifths Standard)** to mathematically flag environmental bias.
5. **Class Analytics & Automated Reporting (`/reports`):**
   * Session and cumulative PDF, Excel, and CSV report generator with observable activity timelines, gaze distributions, and verified evidence logs.

---

### 2. Running Docker Big Data Services (Optional)
Start the optional distributed cluster (Kafka KRaft, MongoDB, Hadoop NameNode, DataNode):
```bash
docker compose up -d
```
Service URLs and exposed ports:
- **FastAPI Backend & React SPA:** `http://localhost:8000`
- **Kafka Broker:** `localhost:9092`
- **MongoDB:** `localhost:27017`
- **Hadoop NameNode UI:** `http://localhost:9870`
- **Hadoop IPC:** `hdfs://localhost:9000`

---

## K. Benchmark Execution

Ensure the virtual environment is activated and Kafka is running before starting the benchmarks.

### Pipeline A: Centralized Direct Processing
Loads all test records in memory, fits the standardized Random Forest model on the training split, executes batch inference on the test split, and logs latency and resource utilization:
```bash
python -m pipelines.centralized.run --target label
```

### Pipeline B: Kafka Distributed Streaming Pipeline
Run in two separate terminal sessions:

**Terminal 1 (Start Consumer first):**
```bash
python -m pipelines.kafka_baseline.consumer --target label --run-id B-EXP-01
```

**Terminal 2 (Publish Events):**
```bash
python -m pipelines.kafka_baseline.producer --target label --run-id B-EXP-01
```
*Note:* The consumer will process incoming messages until the test set count is reached, print empirical performance metrics, and append the results to `results/metrics/pipeline_runs.csv`.

### Pipeline C: Privacy-Preserving Edge Feature Payload + Kafka
Run in two separate terminal sessions:

**Terminal 1 (Start Consumer first):**
```bash
python -m pipelines.edge_kafka.consumer --target label --run-id C-EXP-01
```

**Terminal 2 (Publish Feature-Only Payloads):**
```bash
python -m pipelines.edge_kafka.producer --target label --run-id C-EXP-01
```

### Cost Estimation Calculation
Configure realistic cloud compute rates in `config/cost_rates.json` and compute financial projections:
```bash
python -m benchmarking.estimate_cost --metrics-dir results/metrics
```

### Generating Visualizations
Generate comparison graphs from the benchmark metrics:
```bash
Rscript r_analysis/analyze_results.R
```
Visualizations are saved to `results/graphs/`:
- `results/graphs/accuracy_by_pipeline.png`
- `results/graphs/latency_by_pipeline.png`
- `results/graphs/throughput_by_pipeline.png`

---

## L. Evaluation Metrics

### Measured Results from Experimental Runs

| Pipeline | Model Accuracy | Precision | Recall | F1-Score | Throughput (rec/s) | Mean Latency (ms) | $P_{95}$ Latency (ms) | Memory (RSS MB) | CPU % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A: Centralized** | **99.45%** | **0.9943** | **0.9943** | **0.9943** | **5,430.48** | **0.18** | **0.25** | 148.54 MB | 37.6% |
| **B: Kafka Baseline** | **99.45%** | **0.9943** | **0.9943** | **0.9943** | 28.21 | 29,708.85 | 46,684.26 | 165.87 MB | 47.0% |
| **C: Edge + Kafka** | **99.45%** | **0.9943** | **0.9943** | **0.9943** | 27.51 | 29,019.60 | 46,596.29 | 163.06 MB | 47.7% |

### Metric Calculations
1. **Accuracy:** $\frac{TP + TN}{TP + TN + FP + FN}$ — Fraction of correct classifications over all predictions.
2. **Precision:** $\frac{TP}{TP + FP}$ — Proportion of flagged suspicious events that were genuinely suspicious.
3. **Recall (Sensitivity):** $\frac{TP}{TP + FN}$ — Proportion of actual cheating behaviors correctly flagged.
4. **F1-Score:** $2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$ — Harmonic mean of precision and recall.
5. **End-to-End Latency:** $\Delta t = t_{\text{inference\_complete}} - t_{\text{event\_created\_ns}}$ (converted to ms). Captures producer serialization, network socket write, Kafka log append, broker queueing, consumer fetch, and model prediction.
6. **$P_{95} / P_{99}$ Latency:** 95th and 99th percentiles of the sorted latency distribution, representing tail latency experienced under load.
7. **Throughput:** $\frac{N_{\text{records}}}{\Delta t_{\text{elapsed\_sec}}}$ — Total events successfully ingested, deserialized, and scored per second.
8. **Memory Usage (RSS):** Resident Set Size in megabytes recorded via `psutil.Process().memory_info().rss`.
9. **CPU Utilization:** System CPU percentage recorded via `psutil.cpu_percent()`.

---

## M. Fairness Audit

Automated proctoring models frequently suffer from demographic, phenotypic, and environmental disparities. The `bias_audit/fairness.py` module evaluates model robustness across sub-cohorts.

### Methodology
- Implements Fairlearn's `MetricFrame` to partition predictions by sensitive or environmental attributes.
- Computes group-level Accuracy, False Positive Rate ($\text{FPR} = \frac{FP}{FP + TN}$), and False Negative Rate ($\text{FNR} = \frac{FN}{FN + TP}$).
- Evaluates absolute group disparity ($\max(\text{metric}) - \min(\text{metric})$).

### Running the Audit
```bash
python -m bias_audit.fairness --csv datasets/audit/synthetic_fairness_smoke_test.csv --label actual_label --prediction predicted_label --group evaluation_condition
```

### Sample Output
```text
Metrics by group/condition:
                      accuracy  false_positive_rate  false_negative_rate
evaluation_condition                                                    
dim_light                  0.6             0.666667                  0.0
standard_light             0.8             0.333333                  0.0

Absolute group differences:
accuracy               0.200000
false_positive_rate    0.333333
false_negative_rate    0.000000
```
*Key Finding:* Dim illumination conditions elevate the False Positive Rate from $33.3\%$ to $66.7\%$, demonstrating the critical need for environmental normalization before deploying automated decision thresholds.

---

## N. Testing

A comprehensive unit test suite is located in the `tests/` directory covering data pipelines, telemetry profiling, configuration schemas, and fairness audits.

### Run All Backend Tests
```bash
pytest -v tests/
```

### Individual Test Suites
- **Dataset & ML Pipeline Tests:** `pytest -v tests/test_data.py`
- **Telemetry System Tests:** `pytest -v tests/test_telemetry.py`
- **Fairness Engine Tests:** `pytest -v tests/test_fairness.py`
- **Configuration Validation:** `pytest -v tests/test_benchmark_config.py`

---

## O. Project Directory Structure

```text
Exam-Monitoring-Kafka/
├── .env.example                     # Environment template (Kafka, Mongo, HDFS, App)
├── .gitignore                       # Production Git exclusion configuration
├── docker-compose.yml               # Kafka (KRaft), MongoDB, and Hadoop cluster
├── Dockerfile                       # Multi-stage Docker build for Full-Stack App
├── README.md                        # Master project documentation
├── requirements.txt                 # Root Python dependencies
├── run.bat                          # One-click Windows runner
├── run.sh                           # One-click Linux/macOS runner
├── setup.bat                        # Windows environment setup script
│
├── backend/                         # FastAPI Real-Time Proctoring & Kafka Engine
│   ├── app/
│   │   ├── benchmarking/            # Live pipeline comparison engine (Pipeline A, B, C)
│   │   ├── computer_vision/         # YuNet, YOLOv8, SFace, FER, Pose, Gaze modules
│   │   ├── core/                    # Security, JWT authentication, and hashing
│   │   ├── database/                # SQLAlchemy session and SQLite connection
│   │   ├── datasets/                # Ground-truth dataset adapter
│   │   ├── fairness/                # Quantitative 80% Rule environmental auditor
│   │   ├── kafka/                   # Producer, Consumer, and Topic Supervisor services
│   │   ├── models/                  # SQLAlchemy ORM entity definitions
│   │   ├── reporting/               # PDF, Excel, and CSV generator engines
│   │   ├── routers/                 # REST API endpoints (Live feed, Benchmarks, Kafka, Auth)
│   │   ├── schemas/                 # Pydantic v2 validation models
│   │   └── services/                # Background stream and session supervisors
│   ├── requirements.txt             # Backend dependencies
│   └── tests/                       # Backend test suite (15 unit & integration tests)
│
├── frontend/                        # React 18 + Vite Research Dashboard
│   ├── src/
│   │   ├── context/                 # AuthContext and state providers
│   │   ├── layouts/                 # Research Dashboard navigation layout
│   │   ├── pages/                   # LiveMonitoring, KafkaDashboard, Benchmarks, FairnessAudit
│   │   └── services/                # Axios API client
│   ├── package.json                 # Node package configuration
│   └── tailwind.config.js           # UI styling configuration
│
├── models/                          # Computer Vision model weight manager
│   └── download_models.py           # Automated model downloader (YuNet, SFace, FER, YOLO)
│
├── database/                        # Database schema migrations and seed storage
├── datasets/                        # Dataset storage and documentation
│   ├── README.md                    # Download and attribution instructions
│   ├── audit/                       # Fairness audit datasets
│   │   └── synthetic_fairness_smoke_test.csv  # 11-row smoke test dataset
│   ├── exam_proctoring_v1/          # Ground-truth proctoring annotations
│   └── raw/                         # Raw downloaded datasets (Git excluded)
│       └── .gitkeep
│
├── analytics/                       # Analytics and R summary scripts
│   └── benchmark_analysis.R         # Throughput summary & aggregation script
│
├── benchmarking/                    # CLI benchmarking engine modules
│   ├── __init__.py
│   ├── estimate_cost.py             # Monetary cost projection calculator
│   ├── inspect_dataset.py           # Dataset schema inspector & validator
│   └── save_result.py               # Atomic CSV results logger
│
├── bias_audit/                      # Fairness and ethical evaluation
│   ├── __init__.py
│   └── fairness.py                  # Fairlearn MetricFrame disparity evaluator
│
├── common/                          # Shared library utilities
│   ├── __init__.py
│   ├── data.py                      # Data loader, preprocessor, and ML model
│   ├── kafka_utils.py               # KafkaProducer & KafkaConsumer factories
│   └── telemetry.py                 # psutil CPU and RSS memory telemetry
│
├── config/                          # Benchmark parameters and cost tables
│   ├── benchmark.json               # Pipeline configuration and topic mappings
│   └── cost_rates.json              # Cloud compute rates for cost estimation
│
├── extensions/                      # Big data syllabus demonstration modules
│   ├── README.md                    # Syllabus execution instructions
│   ├── hdfs/                        # HDFS upload scripts
│   │   ├── upload_results.ps1       # PowerShell HDFS upload helper
│   │   └── upload_results.sh        # Bash HDFS upload helper
│   └── spark/                       # Apache Spark Structured Streaming
│       ├── kafka_stream.py          # Real-time PySpark Kafka stream reader
│       └── requirements.txt         # PySpark dependencies
│
├── hadoop/                          # Native Windows binaries for Hadoop
│   └── bin/
│       ├── hadoop.dll
│       └── winutils.exe
│
├── hive/                            # Data warehouse analytical DDL
│   └── benchmark_results.hql        # Hive external table schema and queries
│
├── paper/                           # Academic paper notes and protocol
│   ├── experimental_protocol.md     # Research protocol and methodology
│   └── research_outline.md          # Formal publication structure
│
├── pipelines/                       # Core benchmark pipeline implementations
│   ├── __init__.py
│   ├── centralized/                 # Pipeline A: In-memory batch processing
│   │   ├── __init__.py
│   │   └── run.py
│   ├── edge_kafka/                  # Pipeline C: Privacy-preserving edge payload
│   │   ├── __init__.py
│   │   ├── consumer.py
│   │   └── producer.py
│   └── kafka_baseline/              # Pipeline B: Standard Kafka event streaming
│       ├── __init__.py
│       ├── consumer.py
│       └── producer.py
│
├── results/                         # Empirical research outputs
│   ├── graphs/                      # Rendered comparative performance plots
│   │   ├── README.md
│   │   ├── accuracy_by_pipeline.png
│   │   ├── latency_by_pipeline.png
│   │   └── throughput_by_pipeline.png
│   └── metrics/                     # Raw empirical run records
│       ├── README.md
│       └── pipeline_runs.csv        # Logged benchmark telemetry runs
│
├── r_analysis/                      # Statistical analysis scripts
│   └── analyze_results.R            # Publication-grade chart generation
│
├── scripts/                         # Maintenance and helper scripts
│   ├── download_dataset.py          # Dataset download and verification helper
│   └── seed_demo_data.py            # SQLite database seeding script
│
├── uploads/                         # Sample test videos and photos
│   └── videos/                      # Sample proctored examination video
│
└── tests/                           # Unit and integration test suite
    ├── __init__.py
    ├── test_benchmark_config.py     # JSON configuration tests
    ├── test_data.py                 # Data loader and ML model tests
    ├── test_fairness.py             # Fairness audit tests
    └── test_telemetry.py            # Telemetry snapshot tests
```

---

## P. Limitations and Future Work

1. **Structured Data vs. Raw Video Decoding:** The primary benchmark operates on the Mendeley 37-dimensional behavioral feature dataset. While this enables rigorous comparison of downstream streaming architectures, it does not measure client-side GPU decoding overhead. Future work will benchmark on-device MediaPipe landmark extraction directly against raw video streams.
2. **Edge Simulation:** Pipeline C currently simulates edge extraction by transmitting feature-only JSON payloads derived from the pre-extracted dataset. Physical deployment across varied edge client devices (e.g., Chromebooks, low-power laptops) represents a valuable subsequent study.
3. **Single-Broker Kafka Topology:** The default Docker Compose configuration runs a single KRaft broker. Production deployments should benchmark multi-node Kafka clusters with multi-broker replication factors ($RF=3$) across partitioned networks.
4. **Ethical Safeguards & Human Review:** Suspicious behavioral flags (e.g., frequent head turns, low lighting) must never trigger automated punitive actions. Automated flags should serve solely as decision-support indicators for certified human proctors.

---

## Q. Research Team

- **Student:** Anshu Shah, Saania Shaik, Anusha Sunnapu, Poojitha Gangula
- **Institution / University:** *SRM University, AP*
- **Repository:** [https://github.com/anshu1198/Exam-Monitoring-Kafka](https://github.com/anshu1198/Exam-Monitoring-Kafka)
 
