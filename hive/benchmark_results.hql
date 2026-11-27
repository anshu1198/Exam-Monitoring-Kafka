-- Run in Hive after uploading pipeline_runs.csv to HDFS.
CREATE DATABASE IF NOT EXISTS exam_monitoring;
USE exam_monitoring;
CREATE EXTERNAL TABLE IF NOT EXISTS pipeline_results (
  pipeline STRING, timestamp DOUBLE, records INT, rows_test INT,
  fit_ms DOUBLE, inference_ms DOUBLE, latency_ms_per_record DOUBLE,
  end_to_end_latency_mean_ms DOUBLE, end_to_end_latency_p95_ms DOUBLE,
  throughput_records_sec DOUBLE, cpu_percent DOUBLE, memory_mb DOUBLE,
  accuracy DOUBLE, precision DOUBLE, recall DOUBLE, f1 DOUBLE, roc_auc DOUBLE
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ("separatorChar"=",", "quoteChar"="\"")
STORED AS TEXTFILE LOCATION '/exam-monitoring/results'
TBLPROPERTIES ('skip.header.line.count'='1');
SELECT pipeline, AVG(accuracy) AS avg_accuracy,
       AVG(throughput_records_sec) AS avg_throughput,
       AVG(end_to_end_latency_mean_ms) AS avg_latency_ms
FROM pipeline_results GROUP BY pipeline;
