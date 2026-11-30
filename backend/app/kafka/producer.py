import os
import json
import time
import logging
import uuid
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime

logger = logging.getLogger("exam_monitoring.kafka")

# Topic Definitions
TOPIC_VIDEO_FEATURES = "exam.video.features"
TOPIC_PERSON_DETECTIONS = "exam.person.detections"
TOPIC_MONITORING_EVENTS = "exam.monitoring.events"
TOPIC_ALERTS = "exam.alerts"
TOPIC_BENCHMARK_RESULTS = "exam.benchmark.results"
TOPIC_SYSTEM_METRICS = "exam.system.metrics"

ALL_TOPICS = [
    TOPIC_VIDEO_FEATURES,
    TOPIC_PERSON_DETECTIONS,
    TOPIC_MONITORING_EVENTS,
    TOPIC_ALERTS,
    TOPIC_BENCHMARK_RESULTS,
    TOPIC_SYSTEM_METRICS
]

class KafkaProducerService:
    """
    Dedicated Kafka Producer for Exam Monitoring Events.
    Features:
    - JSON serialization
    - Automatic UUID generation & deduplication keys
    - Retries and partition key routing
    - Graceful fallback: In-memory resilient queue & DLQ if Kafka broker is offline
    - Latency and throughput metrics tracking
    """
    def __init__(self, bootstrap_servers: Optional[str] = None):
        self.bootstrap_servers = bootstrap_servers or os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
        self.enabled = os.getenv("KAFKA_ENABLED", "True").lower() == "true"
        
        self.producer = None
        self.client_type = "none" # "confluent", "kafka-python", or "resilient_fallback"
        self.is_connected = False
        
        # Metrics
        self.messages_sent = 0
        self.messages_failed = 0
        self.total_latency_ms = 0.0
        self.topic_counts: Dict[str, int] = {t: 0 for t in ALL_TOPICS}
        self.dead_letters: List[Dict[str, Any]] = []
        
        # Local event store for offline / fallback processing
        self.local_event_store: Dict[str, List[Dict[str, Any]]] = {t: [] for t in ALL_TOPICS}
        
        self._init_producer()

    def _init_producer(self):
        if not self.enabled:
            logger.info("Kafka integration disabled via configuration. Using resilient local pipeline.")
            self.client_type = "resilient_fallback"
            return

        # Pre-check socket connection with 0.15s timeout to prevent long blocking when broker offline
        host = "localhost"
        port = 9092
        try:
            if ":" in self.bootstrap_servers:
                parts = self.bootstrap_servers.split(",")[0].split(":")
                host = parts[0].strip()
                port = int(parts[1].strip())
            import socket
            sock = socket.create_connection((host, port), timeout=0.15)
            sock.close()
            socket_available = True
        except Exception:
            socket_available = False

        if not socket_available:
            self.client_type = "resilient_fallback"
            self.is_connected = False
            logger.info(f"Kafka broker at {self.bootstrap_servers} is currently unreachable. Operating in resilient fallback mode.")
            return

        # Attempt 1: Try confluent-kafka
        try:
            from confluent_kafka import Producer
            conf = {
                'bootstrap.servers': self.bootstrap_servers,
                'client.id': 'exam-monitoring-producer',
                'retries': 3,
                'retry.backoff.ms': 200,
                'socket.timeout.ms': 1000,
                'message.timeout.ms': 2000,
                'linger.ms': 5
            }
            p = Producer(conf)
            metadata = p.list_topics(timeout=0.5)
            if metadata and metadata.brokers:
                self.producer = p
                self.client_type = "confluent"
                self.is_connected = True
                logger.info(f"Connected to Kafka via confluent_kafka at {self.bootstrap_servers}")
                return
        except Exception as e:
            logger.warning(f"confluent-kafka connection failed: {e}")

        # Attempt 2: Try kafka-python-ng
        try:
            from kafka import KafkaProducer
            p = KafkaProducer(
                bootstrap_servers=self.bootstrap_servers.split(','),
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                retries=3,
                request_timeout_ms=3000,
                max_block_ms=3000
            )
            self.producer = p
            self.client_type = "kafka-python"
            self.is_connected = True
            logger.info(f"Connected to Kafka via kafka-python at {self.bootstrap_servers}")
            return
        except Exception as e:
            logger.warning(f"kafka-python connection failed: {e}")

        # Fallback: Resilient in-memory event store
        self.client_type = "resilient_fallback"
        self.is_connected = False
        logger.info("Kafka broker unreachable; running in resilient local mock/buffer mode.")

    def publish_event(
        self,
        topic: str,
        event_data: Dict[str, Any],
        key: Optional[str] = None,
        partition: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Publishes an event to the specified Kafka topic.
        Guarantees structured schema and records delivery status.
        """
        start_time = time.time()
        
        # Enforce standard event structure
        event = self._normalize_event(event_data, topic)
        event_key = key or str(event.get("student_track_id") or event.get("session_id") or "default")
        
        success = False
        error_msg = None
        
        if self.is_connected and self.producer:
            try:
                if self.client_type == "confluent":
                    payload = json.dumps(event).encode('utf-8')
                    key_bytes = event_key.encode('utf-8')
                    self.producer.produce(topic, key=key_bytes, value=payload)
                    self.producer.poll(0)
                    success = True
                elif self.client_type == "kafka-python":
                    future = self.producer.send(topic, key=event_key, value=event)
                    # Don't block indefinitely on send
                    self.producer.flush(timeout=0.5)
                    success = True
            except Exception as e:
                logger.error(f"Error publishing to Kafka topic {topic}: {e}")
                error_msg = str(e)
                success = False

        if not success:
            # Buffer to resilient local store and DLQ if failed
            if topic not in self.local_event_store:
                self.local_event_store[topic] = []
            self.local_event_store[topic].append(event)
            if error_msg:
                self.dead_letters.append({
                    "event": event,
                    "topic": topic,
                    "error": error_msg,
                    "timestamp": datetime.utcnow().isoformat()
                })
                self.messages_failed += 1
            else:
                success = True # Handled in local fallback buffer

        latency_ms = (time.time() - start_time) * 1000.0
        self.total_latency_ms += latency_ms
        self.messages_sent += 1
        self.topic_counts[topic] = self.topic_counts.get(topic, 0) + 1

        return {
            "status": "published" if success else "failed",
            "topic": topic,
            "event_id": event["event_id"],
            "client_type": self.client_type,
            "latency_ms": round(latency_ms, 3),
            "is_connected": self.is_connected,
            "error": error_msg
        }

    def _normalize_event(self, raw: Dict[str, Any], topic: str) -> Dict[str, Any]:
        """Ensures every published event conforms to research schema specifications."""
        event_id = raw.get("event_id") or str(uuid.uuid4())
        timestamp = raw.get("timestamp") or datetime.utcnow().isoformat()
        return {
            "event_id": event_id,
            "session_id": raw.get("session_id", 0),
            "student_track_id": raw.get("student_track_id", 0),
            "event_type": raw.get("event_type", "GENERIC_MONITORING"),
            "topic": topic,
            "timestamp": timestamp,
            "frame_number": raw.get("frame_number", 0),
            "video_timestamp": raw.get("video_timestamp", 0.0),
            "confidence": round(float(raw.get("confidence", 1.0)), 4),
            "pipeline_id": raw.get("pipeline_id", "pipeline_b_kafka"),
            "event_metadata": raw.get("event_metadata") or raw.get("metadata") or raw
        }

    def get_stats(self) -> Dict[str, Any]:
        avg_latency = (self.total_latency_ms / self.messages_sent) if self.messages_sent > 0 else 0.0
        return {
            "is_connected": self.is_connected,
            "client_type": self.client_type,
            "bootstrap_servers": self.bootstrap_servers,
            "messages_sent": self.messages_sent,
            "messages_failed": self.messages_failed,
            "avg_latency_ms": round(avg_latency, 2),
            "topic_counts": self.topic_counts,
            "dead_letter_count": len(self.dead_letters),
            "local_buffered_count": sum(len(v) for v in self.local_event_store.values())
        }

    def flush(self, timeout: float = 1.0):
        if self.producer:
            try:
                self.producer.flush(timeout=timeout)
            except Exception:
                pass

# Global singleton producer
kafka_producer = KafkaProducerService()
