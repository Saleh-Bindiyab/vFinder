"""
vFinder — Download Models Script
=================================
Pre-downloads YOLO weights to the models/ directory.
Run this script to ensure models are available offline.
"""

import os
import sys

try:
    from ultralytics import YOLO
except ImportError:
    print("Error: ultralytics is not installed. Please run `pip install -r backend/requirements.txt` first.")
    sys.exit(1)

def download_yolo_model(model_name: str = "yolov8n.pt"):
    """
    Downloads the specified YOLO model weights to the models/ directory.
    """
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(project_root, "models")
    os.makedirs(models_dir, exist_ok=True)
    
    model_path = os.path.join(models_dir, model_name)
    
    if os.path.exists(model_path):
        print(f"Model {model_name} already exists at {model_path}")
        return
        
    print(f"Downloading {model_name} to {models_dir}...")
    
    # Temporarily change directory so ultralytics downloads the weights to models_dir
    original_cwd = os.getcwd()
    os.chdir(models_dir)
    
    try:
        # Initializing the YOLO class triggers the download if the file is not found locally
        model = YOLO(model_name)
        print(f"Successfully downloaded and loaded {model_name}.")
    except Exception as e:
        print(f"Failed to download model: {e}")
    finally:
        # Always restore the original working directory
        os.chdir(original_cwd)

if __name__ == "__main__":
    # We use the nano model by default for speed
    download_yolo_model("yolov8n.pt")
