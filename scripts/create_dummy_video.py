"""
vFinder — Create Dummy Video Script
===================================
Generates a short, synthetic video in data/videos/ for unit tests.
This avoids committing large binary video files to Git.
"""

import os
import cv2
import numpy as np

def create_dummy_video(filepath: str, width: int = 1280, height: int = 720, fps: int = 30, duration_sec: int = 2):
    """
    Generate a simple video with a moving circle.
    """
    # Ensure directory exists
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(filepath, fourcc, fps, (width, height))
    
    total_frames = fps * duration_sec
    
    print(f"Generating dummy video at {filepath}...")
    for i in range(total_frames):
        # Create a black frame
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Draw a moving circle (simulating a vehicle)
        x = int((i / total_frames) * width)
        y = height // 2
        cv2.circle(frame, (x, y), 50, (0, 0, 255), -1)  # Red circle
        
        # Add frame number text
        cv2.putText(frame, f"Frame {i}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        out.write(frame)
        
    out.release()
    print("Dummy video generated successfully.")

if __name__ == "__main__":
    # Project root is two levels up from this script (e:\vFinder)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_path = os.path.join(project_root, "data", "videos", "dummy_test.mp4")
    create_dummy_video(target_path)
