import os
import urllib.request
from pathlib import Path

MODELS_DIR = Path(__file__).resolve().parent

MODELS = {
    # OpenCV YuNet face detector (ONNX)
    "face_detection_yunet_2023mar.onnx": "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx",
    # OpenCV SFace face recognition embedding extractor (ONNX)
    "face_recognition_sface_2021dec.onnx": "https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx",
    # FER emotion recognition lightweight model (ONNX)
    "facial_expression_fer.onnx": "https://github.com/onnx/models/raw/main/validated/vision/body_analysis/emotion_ferplus/model/emotion-ferplus-8.onnx",
}

def download_models():
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    print("Checking and downloading computer vision models...")
    for filename, url in MODELS.items():
        dest = MODELS_DIR / filename
        if not dest.exists() or dest.stat().st_size < 1000:
            print(f"Downloading {filename} from {url} ...")
            try:
                urllib.request.urlretrieve(url, dest)
                print(f"Successfully downloaded {filename} ({dest.stat().st_size} bytes)")
            except Exception as e:
                print(f"Failed to download {filename} from {url}: {e}")
        else:
            print(f"Found {filename} ({dest.stat().st_size} bytes)")

    # Also test yolov8n download
    try:
        from ultralytics import YOLO
        yolo_path = MODELS_DIR / "yolov8n.pt"
        if not yolo_path.exists():
            print("Downloading YOLOv8n weights...")
            model = YOLO("yolov8n.pt")
            # Move or save to models dir
            model.save(str(yolo_path))
            print("YOLOv8n downloaded successfully.")
        else:
            print(f"Found {yolo_path.name}")
    except Exception as e:
        print(f"YOLO download note: {e}")

if __name__ == "__main__":
    download_models()

