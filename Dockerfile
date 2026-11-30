FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for OpenCV and GL
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgl1-mesa-glx \
    libglib2.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Download models
RUN python models/download_models.py

EXPOSE 8000

ENV PYTHONPATH=/app/backend
ENV YOLO_CONFIG_DIR=/tmp/ultralytics

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

