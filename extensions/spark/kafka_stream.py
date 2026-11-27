
"""
Spark Structured Streaming Kafka reader.
Displays incoming exam-monitoring events continuously.
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col

# Start Spark
spark = (
    SparkSession.builder
    .appName("ExamMonitoringKafkaStream")
    .config("spark.sql.shuffle.partitions", "2")
    .config(
        "spark.jars.packages",
        "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.5"
    )
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# Read incoming Kafka events
raw = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "exam-events-b")
    .option("startingOffsets", "latest")
    .load()
)

# Extract Kafka metadata and event JSON
parsed = raw.select(
    col("topic"),
    col("partition"),
    col("offset"),
    col("timestamp"),
    col("value").cast("string").alias("event_json")
)

# Display streaming output
query = (
    parsed.writeStream
    .outputMode("append")
    .format("console")
    .option("truncate", "false")
    .option("numRows", "50")
    .trigger(processingTime="2 seconds")
    .start()
)

print("Spark streaming started. Waiting for Kafka events...")

query.awaitTermination()
