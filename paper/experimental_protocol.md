# Experimental protocol (complete before final runs)

## Dataset
- Name/version/DOI:
- Download date:
- Licence:
- File checksum (SHA-256):
- Target label and exact meaning:
- Feature columns used:
- Excluded columns and rationale:
- Missing-value handling:
- Class distribution:

## Split and model
- Use one fixed stratified train/test split (or session/subject-independent split if subject/session IDs exist).
- Save row indices so every pipeline receives identical records.
- Train one model artifact on the training set and reuse it in all pipeline tests.
- Keep model and preprocessing identical across A/B/C.
- Report predictive metrics separately from infrastructure metrics.
- Avoid data leakage: remove IDs, timestamps or fields that encode the label unless explicitly justified.

## Pipeline settings
- A centralized implementation details:
- B Kafka version, partitions, producer acks, batching, consumer group:
- C edge feature payload definition and extraction location:
- Spark version/configuration if Spark is included:
- Hardware, OS, Python, package versions:
- Kafka/MongoDB deployment mode:
- Warm-up duration:
- Number of repeated runs:
- Input event rate and total events:

## Measurements
- Accuracy, precision, recall, F1, ROC-AUC, confusion matrix.
- Producer-to-consumer latency: mean, median, p95, p99.
- Throughput: successfully processed records / elapsed seconds.
- CPU and peak RSS memory.
- Network bytes transferred (measure with a documented OS/container tool).
- Kafka consumer lag and dropped/failed events.
- Cost: measured resource-hours × stated provider/on-prem rates.

## Statistical reporting
- Repeat at least 5 runs where practical.
- Report mean ± standard deviation or median [IQR].
- Use paired comparisons because pipelines process the same test examples.
- State confidence intervals where possible.
- Do not select the best run and report it as typical.

## Fairness
- Define group/condition before analysis.
- Report subgroup counts and uncertainty.
- Use only ethically collected, consented or legitimately public labels.
- Do not infer protected traits from images.
- If no valid group attribute exists, state that fairness subgroup evaluation is not possible with this dataset.

## Interpretation limits
- The structured Mendeley dataset supports downstream feature/classifier tests; it does not test raw video transport or actual on-device extraction.
- Pipeline C from this CSV is a feature-only edge simulation.
- A scripted/simulated dataset may not generalize to real exams.
- Suspicious-behaviour labels do not establish intent or misconduct.
