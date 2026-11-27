#!/usr/bin/env bash
# Run where Hadoop HDFS CLI is configured.
hdfs dfs -mkdir -p /exam-monitoring/results
hdfs dfs -put -f results/metrics/pipeline_runs.csv /exam-monitoring/results/
hdfs dfs -ls -h /exam-monitoring/results
