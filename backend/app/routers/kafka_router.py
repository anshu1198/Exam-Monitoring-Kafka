from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Dict, Any, List
from app.kafka.manager import kafka_manager
from app.kafka.producer import kafka_producer
from app.kafka.consumers import kafka_consumer

router = APIRouter(prefix="/kafka", tags=["Apache Kafka & Streaming Engine"])

@router.get("/status")
def get_kafka_cluster_status():
    """Returns Kafka broker status, connection health, topics, lag, and throughput."""
    return kafka_manager.get_cluster_status()

@router.get("/topics")
def get_kafka_topics():
    """Lists all configured Kafka topics with partition and message counts."""
    status = kafka_manager.get_cluster_status()
    return {
        "topics": status.get("topics", []),
        "total_topics": len(status.get("topics", []))
    }

@router.get("/metrics")
def get_kafka_performance_metrics():
    """Returns detailed producer and consumer metrics, latencies, and rates."""
    prod_stats = kafka_producer.get_stats()
    cons_stats = kafka_consumer.get_stats()
    return {
        "producer": prod_stats,
        "consumer": cons_stats,
        "throughput_summary": {
            "messages_sent": prod_stats["messages_sent"],
            "messages_consumed": cons_stats["messages_consumed"],
            "avg_producer_latency_ms": prod_stats["avg_latency_ms"],
            "avg_consumer_latency_ms": cons_stats["avg_processing_latency_ms"],
            "dead_letter_count": prod_stats["dead_letter_count"]
        }
    }

@router.get("/dead-letters")
def get_dead_letter_queue():
    """Returns messages that failed processing and were rerouted to the dead-letter queue."""
    return {
        "dead_letters": kafka_producer.dead_letters,
        "total_count": len(kafka_producer.dead_letters)
    }

@router.get("/alerts")
def get_recent_stream_alerts():
    """Returns recent monitoring alerts emitted on topic exam.alerts."""
    return {
        "alerts": kafka_consumer.recent_alerts,
        "total_count": len(kafka_consumer.recent_alerts)
    }
