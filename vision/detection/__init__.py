"""
Vehicle Detection Module — Milestone 3
========================================
Contains YOLO-based vehicle detection logic.
"""

from .datatypes import BoundingBox, Detection
from .detector import YOLODetector

__all__ = ["BoundingBox", "Detection", "YOLODetector"]
