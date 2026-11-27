# Exam Monitoring Kafka Benchmark Analysis

f <- "results/metrics/pipeline_runs.csv"

if (!file.exists(f)) {
  stop("Benchmark CSV not found.")
}

d <- read.csv(f, check.names = FALSE)

# Select only the final runs
d <- d[d$pipeline %in% c(
  "A_centralized",
  "B_kafka_corrected",
  "C_edge_feature_kafka_corrected"
), ]

cat("\nFinal Pipeline Summary\n")

print(d[, c(
  "pipeline",
  "rows_test",
  "accuracy",
  "precision",
  "recall",
  "f1",
  "throughput_records_sec",
  "end_to_end_latency_mean_ms"
)])

dir.create(
  "results/graphs",
  recursive = TRUE,
  showWarnings = FALSE
)

# Accuracy comparison
png("results/graphs/accuracy_by_pipeline.png",
    width = 1000, height = 650)

barplot(
  d$accuracy,
  names.arg = c("Centralized", "Kafka", "Edge + Kafka"),
  ylim = c(0, 1),
  ylab = "Accuracy",
  main = "Accuracy Comparison",
  las = 1
)

dev.off()

# Throughput comparison: Kafka and Edge + Kafka only
k <- d[d$pipeline != "A_centralized", ]

png("results/graphs/throughput_by_pipeline.png",
    width = 1000, height = 650)

barplot(
  k$throughput_records_sec,
  names.arg = c("Kafka", "Edge + Kafka"),
  ylab = "Records per Second",
  main = "Kafka Pipeline Throughput Comparison",
  las = 1
)

dev.off()

# End-to-end latency comparison
png("results/graphs/latency_by_pipeline.png",
    width = 1000, height = 650)

barplot(
  k$end_to_end_latency_mean_ms,
  names.arg = c("Kafka", "Edge + Kafka"),
  ylab = "Latency (ms)",
  main = "Mean End-to-End Latency",
  las = 1
)

dev.off()

cat("\nGraphs generated successfully.\n")