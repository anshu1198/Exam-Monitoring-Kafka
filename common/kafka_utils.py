import json
from kafka import KafkaProducer, KafkaConsumer

def make_producer():
    return KafkaProducer(
        bootstrap_servers="localhost:9092",
        value_serializer=lambda x: json.dumps(x).encode("utf-8"),
        acks="all",
        linger_ms=5,
    )

def make_consumer(topic, group_id):
    return KafkaConsumer(
        topic,
        bootstrap_servers="localhost:9092",
        group_id=group_id,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        value_deserializer=lambda b: json.loads(b.decode("utf-8")),
        consumer_timeout_ms=30000,
    )
