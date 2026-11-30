import os
import cv2
import numpy as np
from pathlib import Path

def generate_sample_classroom_video(output_path: str = "classroom_sample.mp4", duration_sec: int = 8, fps: int = 25):
    width, height = 640, 480
    total_frames = int(duration_sec * fps)
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    print(f"Generating realistic multi-student classroom video: {output_path} ({total_frames} frames)...")

    for i in range(total_frames):
        t = i / fps
        frame = np.ones((height, width, 3), dtype=np.uint8) * 235

        # Classroom Board at top
        cv2.rectangle(frame, (120, 20), (520, 100), (45, 90, 45), -1) # Greenboard
        cv2.putText(frame, "LECTURE: COMPUTER VISION & DEEP LEARNING", (140, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
        cv2.putText(frame, "Topic: Multi-Student Face & Activity Detection", (140, 75),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.40, (200, 240, 200), 1)

        # Classroom Desks (Row 1)
        cv2.rectangle(frame, (40, 340), (600, 460), (160, 110, 70), -1)

        # --- Student 1 (Left Desk, S01): Looking forward, then looking away ---
        s1_head_x = 130 + (25 if t > 4.0 else 0)
        cv2.rectangle(frame, (90, 230), (170, 360), (60, 70, 120), -1) # Torso
        cv2.circle(frame, (s1_head_x, 190), 30, (210, 180, 150), -1) # Face
        # Eyes
        cv2.circle(frame, (s1_head_x - 10, 185), 3, (30, 30, 30), -1)
        cv2.circle(frame, (s1_head_x + 10, 185), 3, (30, 30, 30), -1)

        # --- Student 2 (Center Desk, S02): Downward gaze & Phone scenario ---
        s2_head_y = 190 + (12 if t > 2.0 else 0)
        cv2.rectangle(frame, (280, 230), (360, 360), (80, 110, 90), -1) # Torso
        cv2.circle(frame, (320, s2_head_y), 30, (210, 180, 150), -1) # Face
        cv2.circle(frame, (310, s2_head_y - 3), 3, (30, 30, 30), -1)
        cv2.circle(frame, (330, s2_head_y - 3), 3, (30, 30, 30), -1)

        # Student 2 brings phone above desk between t=3s and t=6s
        if 3.0 <= t <= 6.0:
            cv2.rectangle(frame, (325, 280), (345, 315), (20, 20, 20), -1) # Mobile phone object
            cv2.rectangle(frame, (327, 283), (343, 310), (180, 220, 255), -1) # Phone screen

        # --- Student 3 (Right Desk, S03): Fatigue / Head dropping scenario ---
        s3_drop = int(18 * np.sin(min(np.pi, max(0, (t - 3.0) * 1.5)))) if t > 3.0 else 0
        cv2.rectangle(frame, (470, 230), (550, 360), (130, 80, 80), -1) # Torso
        cv2.circle(frame, (510, 190 + s3_drop), 30, (210, 180, 150), -1) # Face
        # Closed eyes during fatigue drop
        if t > 3.5:
            cv2.line(frame, (500, 188 + s3_drop), (506, 188 + s3_drop), (30, 30, 30), 2)
            cv2.line(frame, (514, 188 + s3_drop), (520, 188 + s3_drop), (30, 30, 30), 2)
        else:
            cv2.circle(frame, (503, 185), 3, (30, 30, 30), -1)
            cv2.circle(frame, (517, 185), 3, (30, 30, 30), -1)

        # Classroom lighting variation effect
        cv2.putText(frame, f"Time: {t:.2f}s | Frame: {i}", (20, 470),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (80, 80, 80), 1)

        out.write(frame)

    out.release()
    print(f"Sample video created successfully at: {output_path}")

if __name__ == "__main__":
    generate_sample_classroom_video("uploads/videos/sample_classroom_demo.mp4")

