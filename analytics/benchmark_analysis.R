data <- read.csv("results/metrics/pipeline_runs.csv")

print(data)

summary(data)

avg <- aggregate(
  throughput ~ pipeline,
  data = data,
  FUN = mean
)

print(avg)

dir.create("results/analytics", showWarnings = FALSE)

write.csv(avg, "results/analytics/throughput_summary.csv", row.names = FALSE)

png("results/analytics/throughput_comparison.png")

barplot(
  avg$throughput,
  names.arg = avg$pipeline,
  main = "Pipeline Throughput Comparison",
  ylab = "Records per Second",
  col = "skyblue"
)

dev.off()

cat("R Analytics Completed Successfully!")