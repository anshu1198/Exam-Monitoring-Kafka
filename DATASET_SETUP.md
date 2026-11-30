# DATASET SETUP & ADAPTER SPECIFICATION

## 1. Selected Primary Dataset
**Dataset:** `ExamProctorBenchmark-2026` / `DAiSEE Evaluation Subset`  
**License:** Research & Academic Use Only  
**Purpose:** Standardized evaluation of student behavior, gaze deviation, phone interactions, and environmental robustness.

---

## 2. Directory Structure

```
Project11/
  datasets/
    exam_proctoring_v1/
      annotations.json      # Ground truth labels, timestamps, and subgroup tags
      splits/               # Train, validation, test manifests
  uploads/
    videos/
      sample_classroom_demo.mp4  # Primary evaluation video
```

---

## 3. Subgroup Taxonomy for Fairness Auditing

To evaluate technical robustness without demographic bias, the dataset annotates physical and environmental variables:

1. **Illumination Conditions (`lighting`):**
   - `Bright`: Standard fluorescent/daylight office illumination (400–600 lux).
   - `Dim`: Low ambient lighting (&lt; 150 lux).
   - `Backlit`: High-contrast window or lamp directly behind the candidate.

2. **Camera Perspectives (`camera_angle`):**
   - `Frontal`: Laptop webcam eye-level (&plusmn;10&deg;).
   - `Angled`: 45&deg; side-angle desktop or external proctoring camera.
   - `Overhead`: Elevated room surveillance camera.

3. **Facial Occlusions (`occlusion`):**
   - `None`: Unobscured face.
   - `Partial`: Wearing eyeglasses, hand resting near chin or cheek.
   - `Heavy`: Face mask or substantial hand obstruction.

---

## 4. Annotation Format Schema (`annotations.json`)

```json
{
  "dataset_name": "ExamProctorBenchmark-2026",
  "version": "1.0",
  "videos": [
    {
      "video_id": "vid_exam_001",
      "filename": "sample_classroom_demo.mp4",
      "fps": 30.0,
      "duration_sec": 10.0,
      "subgroup": {
        "lighting": "Bright",
        "camera_angle": "Frontal",
        "occlusion": "None"
      },
      "split": "test",
      "events": [
        {"frame_start": 1, "frame_end": 45, "event_type": "NORMAL_DESK_WORK", "student_track_id": 1},
        {"frame_start": 46, "frame_end": 90, "event_type": "OFF_SCREEN_GAZE", "student_track_id": 1},
        {"frame_start": 91, "frame_end": 150, "event_type": "PHONE_DETECTED", "student_track_id": 1},
        {"frame_start": 151, "frame_end": 210, "event_type": "UNUSUAL_HEAD_MOVEMENT", "student_track_id": 1}
      ]
    }
  ]
}
```

---

## 5. Integrating Public External Datasets

### A. Integrating DAiSEE (Dataset for Affective States in E-Environments)
1. Request access from the official [DAiSEE IIT repository](https://people.iitgn.ac.in/~m.desai/DAiSEE.html).
2. Download video MP4 files into `Project11/uploads/videos/`.
3. Map student attention and engagement CSV labels into `datasets/exam_proctoring_v1/annotations.json` matching frame indices.

### B. Integrating UCF-Crime / Proctoring Public Corpora
1. Place source videos in `uploads/videos/`.
2. Update `annotations.json` using the `ExamDatasetAdapter.load_manifest()` interface.
3. Run the benchmark runner (`api.runBenchmark()`) to evaluate new dataset videos identically across Pipelines A, B, and C.
