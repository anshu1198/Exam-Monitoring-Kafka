# Paper outline

## Title
A Reproducible Benchmark of Exam Monitoring Pipelines: A Kafka Study

## Abstract (write after experiments)
Problem, three pipeline designs, dataset, metrics, key measured findings, limitations.

## 1. Introduction
Online exam monitoring context; why pipeline architecture matters; research question and contributions.

## 2. Related Work
Online proctoring datasets, privacy-preserving edge processing, Kafka/streaming benchmarks, algorithmic fairness.

## 3. Dataset and Task
Dataset provenance, licence, schema, labels, class balance, limitations and preprocessing.

## 4. Methods
A centralized baseline; B Kafka pipeline; C edge-feature + Kafka pipeline; shared model/split; reproducibility settings.

## 5. Experimental Setup
Hardware/software, Kafka configuration, workloads, repeated runs and metrics.

## 6. Results
Predictive quality, latency distributions, throughput, resource/network use, cost and fairness audit.

## 7. Discussion
Which design wins under which conditions and why; trade-offs among latency, throughput, privacy and cost.

## 8. Limitations and Ethics
Dataset realism, simulated edge path, labels, subgroup availability, privacy, human review.

## 9. Conclusion
Answer the research question based only on measured evidence.
