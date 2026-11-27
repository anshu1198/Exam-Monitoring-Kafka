"""
Dataset Download and Verification Helper for Exam Monitoring Kafka Benchmark

Dataset: Students suspicious behaviors detection dataset for AI-powered online exam proctoring
Authors: Md. Sanzidul Hossen, Mohammad Shorif Uddin (2025)
DOI: 10.17632/39xs8th543.1
Licence: Creative Commons Attribution 4.0 International (CC BY 4.0)
Landing Page: https://data.mendeley.com/datasets/39xs8th543
Direct Download Link: https://prod-dls-edp-service.s3.amazonaws.com/39xs8th543/1/data.zip
"""

import sys
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT / "datasets" / "raw" / "proctoring.csv"

EXPECTED_COLUMNS = [
    "face_present", "no_of_face", "face_x", "face_y", "face_w", "face_h",
    "left_eye_x", "left_eye_y", "right_eye_x", "right_eye_y",
    "nose_tip_x", "nose_tip_y", "mouth_x", "mouth_y", "face_conf",
    "hand_count", "left_hand_x", "left_hand_y", "right_hand_x", "right_hand_y",
    "hand_obj_interaction", "head_pose", "head_pitch", "head_yaw", "head_roll",
    "phone_present", "phone_loc_x", "phone_loc_y", "phone_conf",
    "gaze_on_script", "gaze_direction", "gazePoint_x", "gazePoint_y",
    "pupil_left_x", "pupil_left_y", "pupil_right_x", "pupil_right_y",
    "label"
]


def verify_dataset(path: Path) -> bool:
    if not path.exists():
        print(f"[!] Dataset not found at: {path}")
        return False
    
    file_bytes = path.read_bytes()
    sha256 = hashlib.sha256(file_bytes).hexdigest()
    print(f"[+] Found dataset file: {path}")
    print(f"[+] File size: {len(file_bytes):,} bytes")
    print(f"[+] SHA-256 Checksum: {sha256}")

    try:
        import pandas as pd
        df = pd.read_csv(path)
        print(f"[+] Row count: {len(df):,}")
        print(f"[+] Column count: {len(df.columns)}")
        
        missing_cols = [c for c in EXPECTED_COLUMNS if c not in df.columns]
        if missing_cols:
            print(f"[-] Warning: Missing expected columns: {missing_cols}")
            return False
        
        print("[+] All expected behavioral features and target 'label' present.")
        print(f"[+] Target label distribution:\n{df['label'].value_counts().to_dict()}")
        return True
    except Exception as e:
        print(f"[-] Error reading dataset with pandas: {e}")
        return False


def main():
    print("=" * 70)
    print("Exam Monitoring Dataset Verification & Download Helper")
    print("=" * 70)
    
    if DATASET_PATH.exists():
        print(f"Checking existing dataset at: {DATASET_PATH}")
        if verify_dataset(DATASET_PATH):
            print("\n[SUCCESS] Dataset is properly verified and ready for benchmarking.")
            return 0
        else:
            print("\n[WARNING] Existing dataset does not match expected schema.")

    print("\n--- Download Instructions ---")
    print("1. Visit the official Mendeley Data repository:")
    print("   https://data.mendeley.com/datasets/39xs8th543/1")
    print("2. Download the proctoring CSV dataset file.")
    print("3. Ensure the destination directory exists:")
    print(f"   {DATASET_PATH.parent}")
    print("4. Save the file exactly as:")
    print(f"   {DATASET_PATH}")
    print("\nAlternatively, if curl / requests is available, download directly from the portal.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
