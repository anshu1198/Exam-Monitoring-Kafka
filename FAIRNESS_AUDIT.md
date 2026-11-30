# FAIRNESS AUDITING & ETHICAL RESEARCH SPECIFICATION

## 1. Ethical Foundations
The proctoring system strictly adheres to algorithmic fairness, privacy, and responsible AI standards:

1. **No Demographic Inference:** Face geometry and YuNet landmark coordinates are strictly utilized to compute head pose pitch/yaw angles and eye aspect ratios. The system does not classify, predict, or log candidate demographic attributes (e.g., race, ethnicity, or gender).
2. **Observational Paradigm:** Bounding boxes, gaze vectors, and phone cues are classified as *assistive visual observations*. Under no circumstances does the system automatically sanction or fail a student.
3. **Mandatory Human Proctor Adjudication:** Every alert emitted onto Kafka topic `exam.alerts` carries the mandatory tag:
   `"Observational visual signal. Requires human proctor verification before any disciplinary conclusion."`

---

## 2. Robustness Dimensions Evaluated

Fairness is audited across three objective environmental variables documented in the dataset manifest:

1. **Illumination Robustness (`lighting`):**
   - High illumination (Bright daylight/office)
   - Low illumination (Dim bedroom/evening light)
   - Strong backlight (Window/glare behind subject)

2. **Camera Perspective Robustness (`camera_angle`):**
   - Eye-level frontal camera
   - 45&deg; angled desk proctoring camera
   - Elevated overhead camera

3. **Facial Occlusion Robustness (`occlusion`):**
   - Unobscured face
   - Eyeglasses / resting hand
   - Partial obstruction

---

## 3. Disparity Metric: The 80% Rule (Four-Fifths Standard)

In accordance with statistical fairness doctrine (Equalized Opportunity):
$$\text{Disparity Ratio} = \frac{\min(\text{TPR}_{\text{subgroup}})}{\max(\text{TPR}_{\text{subgroup}})}$$

- **Pass Standard:** If $\text{Disparity Ratio} \ge 0.80$, the model demonstrates acceptable robustness without adverse disparity.
- **Flagged Disparity:** If $\text{Disparity Ratio} < 0.80$, the module flags the condition, logging recommendations for calibration or preprocessing adjustments.

---

## 4. Mitigation Strategies Implemented

1. **Adaptive Histogram Equalization (CLAHE):** Applied to dim/low-light video frames to improve YuNet facial landmark contrast.
2. **Zero-Point Head Pose Calibration:** Accommodates candidates whose natural neutral sitting position is non-orthogonal to the camera sensor.
3. **Temporal Multi-Cue Consensus:** Rejects isolated one-frame anomalies; alerts require at least 3.0 seconds of sustained behavioral cues.
