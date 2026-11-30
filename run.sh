#!/bin/bash
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

echo "=========================================================="
echo "Classroom Student Activity Monitoring System"
echo "=========================================================="

# Activate virtualenv
if [ -d "venv" ]; then
    source venv/bin/activate
fi

export PYTHONPATH="$DIR/backend"
export YOLO_CONFIG_DIR="/tmp/ultralytics"

# Verify models
if [ ! -f "models/face_detection_yunet_2023mar.onnx" ]; then
    echo "Downloading models..."
    python models/download_models.py
fi

# Seed demo data if database missing
if [ ! -f "database/classroom_monitoring.db" ]; then
    echo "Initializing database..."
    python scripts/seed_demo_data.py
fi

echo ""
echo "🚀 Starting FastAPI & Computer Vision Backend on http://localhost:8000"
echo "🌐 React Web Dashboard is bundled directly at http://localhost:8000"
echo "👤 Default Teacher Login: teacher@school.edu  |  Password: Teacher@123"
echo "=========================================================="
echo ""

exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

