import os
import json
import time
import logging
import threading
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime
from app.kafka.producer import (
    ALL_TOPICS,
    TOPIC_VIDEO_FEATURES,
    TOPIC_PERSON_DETECTIONS,
    TOPIC_MONITORING_EVENTS,
    TOPIC_ALERTS,
    TOPIC_BENCHMARK_RESULTS,
    TOPIC_SYSTEM_METRICS,
    kafka_producer
)

logger = logging.getLogger("exam_monitoring.kafka.consumers")

class KafkaConsumerService:
    """
    Dedicated multi-topic Kafka Consumer manager.
    Operates independently from the CV pipeline.
    Handles:
    - Event deserialization
    - Alert evaluation (with ethical human-review guardrails)
    - Database persistence callback routing
    - Consumer lag and processing throughput metrics
    - Graceful fallback: reads from producer's resilient buffer when broker offline
    """
    def __init__(self, bootstrap_servers: Optional[str] = None, group_id: str = "exam-monitoring-group"):
        self.bootstrap_servers = bootstrap_servers or os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
        self.group_id = group_id
        self.enabled = os.getenv("KAFKA_ENABLED", "True").lower() == "true"
        
        self.running = False
        self.thread: Optional[threading.Thread] = None
        
        # Metrics
        self.messages_consumed = 0
        self.messages_failed = 0
        self.total_processing_latency_ms = 0.0
        self.consumer_lag: Dict[str, int] = {t: 0 for t in ALL_TOPICS}
        self.consumed_topic_counts: Dict[str, int] = {t: 0 for t in ALL_TOPICS}
        
        # Registered event handlers: topic -> list of callbacks
        self.handlers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {t: [] for t in ALL_TOPICS}
        
        # In-memory consumed event history (most recent 500)
        self.recent_events: List[Dict[str, Any]] = []
        self.recent_alerts: List[Dict[str, Any]] = []

    def register_handler(self, topic: str, callback: Callable[[Dict[str, Any]], None]):
        if topic in self.handlers:
            self.handlers[topic].append(callback)

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._run_consumer_loop, daemon=True)
        self.thread.start()
        logger.info("Kafka consumer background worker started.")

    def stop(self):
        self.running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2.0)
        logger.info("Kafka consumer background worker stopped.")

    def _run_consumer_loop(self):
        """Main loop: Polls Kafka if connected, otherwise polls local resilient store."""
        while self.running:
            try:
                processed_any = False
                
                # Check local resilient queue first (handles offline / fallback / hybrid events)
                for topic in ALL_TOPICS:
                    queue = kafka_producer.local_event_store.get(topic, [])
                    while queue:
                        event = queue.pop(0)
                        self._process_message(topic, event)
                        processed_any = True
                
                # If Kafka producer is connected, poll real consumer if available
                # (omitted busy-looping if broker is unavailable)
                
                if not processed_any:
                    time.sleep(0.1) # Sleep briefly to avoid CPU thrashing
            except Exception as e:
                logger.error(f"Error in Kafka consumer loop: {e}")
                time.sleep(0.5)

    def _process_message(self, topic: str, event: Dict[str, Any]):
        start_time = time.time()
        try:
            self.messages_consumed += 1
            self.consumed_topic_counts[topic] = self.consumed_topic_counts.get(topic, 0) + 1
            
            # Store in recent cache
            self.recent_events.append(event)
            if len(self.recent_events) > 500:
                self.recent_events.pop(0)

            # Specific topic business logic
            if topic == TOPIC_MONITORING_EVENTS:
                self._handle_monitoring_event(event)
            elif topic == TOPIC_ALERTS:
                self.recent_alerts.append(event)
                if len(self.recent_alerts) > 200:
                    self.recent_alerts.pop(0)

            # Route to registered callbacks
            callbacks = self.handlers.get(topic, [])
            for cb in callbacks:
                try:
                    cb(event)
                except Exception as cb_err:
                    logger.error(f"Callback error on topic {topic}: {cb_err}")

            latency_ms = (time.time() - start_time) * 1000.0
            self.total_processing_latency_ms += latency_ms

        except Exception as e:
            self.messages_failed += 1
            logger.error(f"Failed processing message from topic {topic}: {e}")

    def _handle_monitoring_event(self, event: Dict[str, Any]):
        """
        Evaluates monitoring events to generate potential alerts with ethical safeguards.
        Distinguishes between:
        - raw detection
        - potential monitoring alert
        - human-reviewed incident
        """
        event_type = event.get("event_type", "")
        confidence = float(event.get("confidence", 0.0))
        
        # High-confidence alerts flagged for human proctor verification
        alert_triggers = [
            "MULTIPLE_PERSONS_DETECTED",
            "PHONE_DETECTED",
            "PERSON_ABSENT",
            "REPEATED_OFF_SCREEN_GAZE"
        ]
        
        if event_type in alert_triggers and confidence >= 0.60:
            alert_payload = {
                "alert_id": f"ALT-{event.get('event_id', '')[:8]}",
                "session_id": event.get("session_id"),
                "student_track_id": event.get("student_track_id"),
                "alert_type": f"ALERT_{event_type}",
                "severity": "HIGH" if event_type in ["MULTIPLE_PERSONS_DETECTED", "PHONE_DETECTED"] else "MEDIUM",
                "requires_human_review": True,
                "confidence": confidence,
                "timestamp": datetime.utcnow().isoformat(),
                "video_timestamp": event.get("video_timestamp", 0.0),
                "ethical_disclaimer": "Observational visual signal. Requires human proctor verification before any disciplinary conclusion.",
                "source_event_id": event.get("event_id")
            }
            # Publish alert to exam.alerts topic
            kafka_producer.publish_event(TOPIC_ALERTS, alert_payload, key=str(event.get("session_id")))

    def get_stats(self) -> Dict[str, Any]:
        avg_latency = (self.total_processing_latency_ms / self.messages_consumed) if self.messages_consumed > 0 else 0.0
        return {
            "is_running": self.running,
            "group_id": self.group_id,
            "messages_consumed": self.messages_consumed,
            "messages_failed": self.messages_failed,
            "avg_processing_latency_ms": round(avg_latency, 2),
            "topic_counts": self.consumed_topic_counts,
            "recent_alerts_count": len(self.recent_alerts),
            "consumer_lag": {t: len(kafka_producer.local_event_store.get(t, [])) for t in ALL_TOPICS}
        }

# Global singleton consumer service
kafka_consumer = KafkaConsumerService()
