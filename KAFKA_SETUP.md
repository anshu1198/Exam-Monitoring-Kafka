# APACHE KAFKA INTEGRATION & SETUP GUIDE

## 1. Overview
The exam monitoring backend integrates Apache Kafka to support distributed event streaming, fault-tolerant persistence, and scalable consumer groups.

### Key Capabilities
- **KRaft Mode (No ZooKeeper Required):** Operates on lightweight, modern Kafka 3.7+ architecture.
- **Client Libraries:** Compatible with both `confluent-kafka` and `kafka-python-ng`.
- **Resilient Fallback Mode:** When an external Kafka broker is not running, the backend automatically transitions to an in-memory priority queue and local event buffer without crashing or interrupting ongoing exams.

---

## 2. Docker Compose Setup (KRaft Mode)

To start the full Kafka cluster locally with persistent storage:

```bash
# Navigate to the project root
docker compose up -d kafka
```

Verify broker health:
```bash
docker compose ps
docker compose logs -f kafka
```

The broker exposes:
- Port `9092` internally within Docker network.
- Port `9094` externally for host development (`localhost:9094`).

---

## 3. Native Local Setup (Without Docker)

If running an external Kafka distribution (e.g., Apache Kafka binary package):

1. Download Apache Kafka 3.7+ binary from [https://kafka.apache.org/downloads](https://kafka.apache.org/downloads).
2. Generate Cluster UUID:
   ```bash
   KAFKA_CLUSTER_ID="$(./bin/kafka-storage.sh random-uuid)"
   ```
3. Format Log Directories:
   ```bash
   ./bin/kafka-storage.sh format -t $KAFKA_CLUSTER_ID -c ./config/kraft/server.properties
   ```
4. Start Kafka Broker:
   ```bash
   ./bin/kafka-server-start.sh ./config/kraft/server.properties
   ```

---

## 4. Environment Configuration

Configure the backend via environment variables in `.env`:

```env
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
KAFKA_ENABLED=true
KAFKA_CONSUMER_GROUP=exam-monitoring-group
KAFKA_PRODUCER_RETRIES=3
KAFKA_RETRY_BACKOFF_MS=200
```

---

## 5. Topic Management CLI Commands

List all registered exam topics:
```bash
docker exec -it exam_monitoring_kafka kafka-topics.sh --bootstrap-server localhost:9092 --list
```

Describe topic partitioning:
```bash
docker exec -it exam_monitoring_kafka kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic exam.monitoring.events
```

Consume live monitoring events from console:
```bash
docker exec -it exam_monitoring_kafka kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic exam.monitoring.events --from-beginning
```

---

## 6. Dead-Letter Queue (DLQ) & Failure Handling

When a consumer encounters repeated deserialization errors or database timeout failures:
1. The message is tagged with failure metadata and error trace.
2. The event is rerouted to the internal Dead-Letter store.
3. The dead letters can be inspected via the REST endpoint `/api/v1/kafka/dead-letters` or via the Kafka Telemetry dashboard tab.
