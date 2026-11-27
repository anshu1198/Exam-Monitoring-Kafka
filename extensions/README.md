# Syllabus extensions (optional integration modules)

The measured, runnable benchmark core is Python + Kafka (A/B/C). These files provide separate integration demonstrations for the remaining syllabus tools. Do not claim these integrations were executed unless you run them in an installed Hadoop/Spark/Hive environment.

- Spark: install Java 17, then `pip install -r extensions/spark/requirements.txt`; start Kafka and run `spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.5 extensions/spark/kafka_stream.py`. The script reads the B topic and prints Kafka events.
- HDFS: with Hadoop configured, run `powershell -ExecutionPolicy Bypass -File extensions/hdfs/upload_results.ps1` after at least one pipeline creates the metrics CSV.
- Hive: after the HDFS upload, run `hive -f hive/benchmark_results.hql`. This creates an external table and summary query. Verify CSV schema/header compatibility before interpreting results.
- R: install R; run `Rscript r_analysis/analyze_results.R` after generating metrics.

The Spark reader is an integration demonstration, not a Spark-based classifier benchmark. The actual A/B/C classification metrics are produced by the Python benchmark.
