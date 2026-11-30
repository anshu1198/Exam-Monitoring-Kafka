# COMPREHENSIVE INSTALLATION & REPRODUCIBILITY GUIDE

## 1. System Requirements
- **Operating System:** Windows 10/11, macOS, or Linux (Ubuntu 20.04+)
- **Python:** Python 3.11+
- **Node.js:** Node.js v18.0+ or v22+
- **Docker:** Docker Desktop with Compose v2+ (optional, for native Kafka broker)

---

## 2. Fast Step-by-Step Installation

### Step A: Clone / Navigate to Project
```bash
cd "Project11 2/Project11"
```

### Step B: Python Backend Setup
```bash
# 1. Install dependencies
pip install -r backend/requirements.txt

# 2. Download and verify ONNX vision models (YuNet, SFace, FER, YOLOv8)
python models/download_models.py

# 3. Seed demo teacher, student, and classroom database
python scripts/seed_demo_data.py
```

### Step C: React Frontend Setup
```bash
cd frontend
npm install
npm run build
cd ..
```

---

## 3. Starting Apache Kafka

### Option 1: Docker KRaft Kafka (Recommended)
```bash
docker compose up -d kafka
```
Verify Kafka is running on `localhost:9092`:
```bash
docker compose ps
```

### Option 2: Running Without Docker (Resilient Fallback Mode)
If Docker or an external Kafka broker is not running, the application **automatically detects broker absence** and starts in resilient local buffer mode. All benchmark experiments, live monitoring feeds, and fairness audits continue to function seamlessly.

---

## 4. Starting the Application

### Single Command (Windows):
```cmd
run.bat
```

### Manual Command:
```bash
# Set PYTHONPATH
export PYTHONPATH=backend    # Linux/Mac
$env:PYTHONPATH="backend"   # Windows PowerShell

# Start FastAPI and SPA Server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open your browser at:
`http://localhost:8000`

---

## 5. Running the Automated Test Suite

Run the full automated test suite covering all computer vision, Kafka streaming, and research benchmarking modules:

```bash
# Set environment
$env:PYTHONPATH="backend"
$env:YOLO_CONFIG_DIR="$PWD/scratch/ultralytics"

# Execute all tests
pytest backend/tests/test_system.py backend/tests/test_kafka_and_research.py -v
```

Expected result:
```
======================= 15 passed in 55.0s =======================
```

---

## 6. Accessing the Research Dashboards

Navigate to `http://localhost:8000`:
- **Default Teacher Account:** `teacher@school.edu` | Password: `Teacher@123`
- **Default Admin Account:** `admin@classroom.ai` | Password: `admin123`

Dashboard Links:
1. **Main Exam Dashboard:** `http://localhost:8000/`
2. **Live Exam Monitoring:** `http://localhost:8000/live`
3. **Kafka Cluster Telemetry:** `http://localhost:8000/kafka`
4. **Pipeline Benchmark Dashboard:** `http://localhost:8000/benchmarks`
5. **Bias & Fairness Audit:** `http://localhost:8000/fairness`
6. **FastAPI Swagger API:** `http://localhost:8000/docs`
