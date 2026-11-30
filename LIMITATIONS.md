# KNOWN LIMITATIONS & RESEARCH SCOPE

## 1. Ethical & Epistemological Boundaries
1. **Visual Behavior vs Mental Intent:** Computer vision models observe physical geometric changes (e.g. eye aspect ratio, pitch/yaw angles, presence of rectangular handheld objects). They cannot measure deception, intent, or cognitive comprehension.
2. **Facial Expression Ambiguity:** Facial expression classifications (FER) are heavily context-dependent. A frown or brow furrow frequently indicates concentration or reading strain rather than negative affective valence or cheating.
3. **No Automated Punishment:** The system is explicitly designed as a *decision-support system* for human proctors. Direct automated sanctions are ethically prohibited.

---

## 2. Technical & Environmental Limitations
1. **Extreme Low Light (&lt;50 Lux):** In severely dark testing rooms without screen illumination, YuNet landmark localization confidence decreases by approximately 15–20%.
2. **Camera Field of View Occlusion:** When candidates place writing materials or secondary devices completely outside the camera's optical cone of vision, visual detection is physically impossible without supplementary secondary cameras.
3. **Energy Profiling Accuracy:** Hardware power draws are reported via software CPU percentage proxies unless physical hardware monitoring interfaces (e.g., Intel RAPL or NVIDIA NVML) are supported by the host machine.

---

## 3. Distributed Architecture Limitations
1. **Network Partitions in Kafka:** In multi-node remote setups, high-latency WAN links between edge clients and cloud brokers can increase buffering times. Pipeline C mitigates this by transmitting ultra-compact metadata instead of raw video frames.
2. **Local Fallback Storage Limits:** While running in resilient fallback mode (broker offline), events are buffered in memory and bounded to prevent excessive RAM growth.

---

## 4. Troubleshooting Guide

| Issue | Root Cause | Solution |
|---|---|---|
| Kafka status displays `LOCAL_BUFFER_MODE` | Docker Kafka container is not started | Run `docker compose up -d kafka` or let the resilient fallback handle streaming locally |
| `PermissionError: settings.json` in Ultralytics | Restricted AppData directory on Windows | Set environment variable `$env:YOLO_CONFIG_DIR="$PWD/scratch/ultralytics"` |
| Video file not found warning | Video path moved or missing | The dataset adapter automatically falls back to generating a synthetic frame sequence with identical test annotations |
| React UI not reflecting latest code | Production dist not built | Run `cd frontend && npm run build` to update the FastAPI static assets |
