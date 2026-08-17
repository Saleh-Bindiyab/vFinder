"""
Datatypes for the Detection Module
==================================
Structured objects representing YOLO bounding boxes and detections.
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class BoundingBox:
    """
    Coordinates of a bounding box.
    Format is (x1, y1, x2, y2) where (x1, y1) is the top-left corner
    and (x2, y2) is the bottom-right corner.
    Coordinates are relative to the original frame.
    """
    x1: int
    y1: int
    x2: int
    y2: int
    
    @property
    def width(self) -> int:
        return self.x2 - self.x1
        
    @property
    def height(self) -> int:
        return self.y2 - self.y1
        
    @property
    def center(self) -> Tuple[int, int]:
        return (self.x1 + self.width // 2, self.y1 + self.height // 2)


@dataclass
class Detection:
    """
    A single object detected in a frame.
    """
    bbox: BoundingBox
    class_id: int
    class_name: str
    confidence: float
    
    # Track ID will be assigned in Milestone 4 by ByteTrack
    track_id: int = -1
