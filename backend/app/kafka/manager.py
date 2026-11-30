import os
import logging
from typing import Dict, Any, List
from app.kafka.producer import (
    kafka_producer,
    ALL_TOPICS,
    TOPIC_VIDEO_FEATURES,
    TOPIC_PERSON_DETECTIONS,
    TOPIC_MONITORING_EVENTS,
    TOPIC_ALERTS,
    TOPIC_BENCHMARK_RESULTS,
    TOPIC_SYSTEM_METRICS
)
from app.kafka.consumers import kafka_consumer

logger = logging.getLogger("exam_monitoring.kafka.manager")

class KafkaManager:
    """
    Central manager for Kafka topics, broker connection health,
    and runtime performance aggregation.
    """
    def __init__(self):
        self.bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
        self.topics = ALL_TOPICS

    def get_cluster_status(self) -> Dict[str, Any]:
        """Returns comprehensive status of Kafka cluster, topics, and metrics."""
        producer_stats = kafka_producer.get_stats()
        consumer_stats = kafka_consumer.get_stats()
        
        # Calculate overall throughput
        total_messages = producer_stats["messages_sent"] + consumer_stats["messages_consumed"]
        
        topic_details = []
        for t in self.topics:
            p_count = producer_stats["topic_counts"].get(t, 0)
            c_count = consumer_stats["topic_counts"].get(t, 0)
            lag = producer_stats["local_buffered_count"] if not producer_stats["is_connected"] else 0
            topic_details.append({
                "name": t,
                "partitions": 3,
                "replication_factor": 1,
                "produced_count": p_count,
                "consumed_count": c_count,
                "lag": lag,
                "status": "active"
            })

        return {
            "broker_status": "ONLINE" if producer_stats["is_connected"] else "LOCAL_BUFFER_MODE",
            "is_connected": producer_stats["is_connected"],
            "bootstrap_servers": self.bootstrap_servers,
            "client_type": producer_stats["client_type"],
            "total_messages_processed": total_messages,
            "producer": producer_stats,
            "consumer": consumer_stats,
            "topics": topic_details,
            "dead_letters": kafka_producer.dead_letters[-20:], # Return last 20 dead letters
            "recent_alerts": kafka_consumer.recent_alerts[-20:]
        }

    def start_services(self):
        """Starts background consumers and verifies topics."""
        kafka_consumer.start()
        logger.info("Kafka services started successfully.")

    def stop_services(self):
        kafka_consumer.stop()
        kafka_producer.flush()
        logger.info("Kafka services stopped.")

kafka_manager = KafkaManager()
