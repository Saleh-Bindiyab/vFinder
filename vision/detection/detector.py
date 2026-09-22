"""
YOLO Vehicle Detector Module
============================
Wraps Ultralytics YOLOv8 for vehicle detection.
"""

import logging
from typing import List

import numpy as np

# We handle the import dynamically or gracefully in case the package isn't installed
try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

from .datatypes import BoundingBox, Detection

logger = logging.getLogger(__name__)


class YOLODetector:
    """
    Vehicle detector using YOLOv8.
    """

    # COCO dataset class IDs for vehicles
    VEHICLE_CLASSES = {
        1: "bicycle",
        2: "car",
        3: "motorcycle",
        5: "bus",
        6: "train",
        7: "truck"
    }

    def __init__(self, model_path: str, confidence_threshold: float = 0.5):
        """
        Args:
            model_path: Path to the YOLOv8 weights file (e.g., 'models/yolov8n.pt').
            confidence_threshold: Minimum confidence to consider a detection valid.
        """
        if YOLO is None:
            raise RuntimeError("The 'ultralytics' package is not installed. Please install it to use YOLODetector.")
            
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        
        logger.info(f"Loading YOLO model from {model_path}...")
        # Load the model. ultralytics will automatically download 'yolov8n.pt' if it's not present locally
        self.model = YOLO(model_path)
        logger.info("YOLO model loaded successfully.")

    def detect(self, frame_rgb: np.ndarray) -> List[Detection]:
        """
        Run inference on a single frame and return vehicle detections.
        
        Args:
            frame_rgb: An RGB image array (typically from FramePreprocessor).
            
        Returns:
            A list of Detection objects containing vehicle bounding boxes.
        """
        # Run inference
        # verbose=False prevents YOLO from spamming the console for every frame
        results = self.model(frame_rgb, verbose=False)
        
        detections = []
        
        # We only process the first result since we passed a single frame
        if len(results) > 0:
            result = results[0]
            
            # Extract bounding boxes, confidences, and class IDs
            boxes = result.boxes
            
            for box in boxes:
                # get scalar values
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                
                # Check confidence threshold and if it's a vehicle
                if conf >= self.confidence_threshold and cls_id in self.VEHICLE_CLASSES:
                    # Get xyxy coordinates and cast to int
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    
                    bbox = BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2)
                    detection = Detection(
                        bbox=bbox,
                        class_id=cls_id,
                        class_name=self.VEHICLE_CLASSES[cls_id],
                        confidence=conf
                    )
                    
                    detections.append(detection)
                    
        return detections
