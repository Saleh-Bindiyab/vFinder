"""
ANPR Datatypes — Milestone 8
==============================
Typed result containers for the Automatic Number Plate Recognition pipeline.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional


@dataclass
class PlateDetection:
    """
    A single successful plate read from a tracked vehicle crop.

    Attributes:
        track_id:      ByteTracker ID the plate was read from.
        raw_text:      Raw OCR output string (unprocessed).
        plate_number:  Cleaned, normalized plate text (e.g. "MH12AB1234").
        confidence:    Combined confidence score in [0.0, 1.0].
        bbox:          Vehicle bounding box at time of read: {"x1", "y1", "x2", "y2"}.
        frame_index:   Frame number when the plate was read.
        timestamp:     Wall-clock timestamp of the read.
        is_valid:      True if plate_number passes the format validator.
    """
    track_id: int
    raw_text: str
    plate_number: str
    confidence: float
    bbox: Dict[str, int]
    frame_index: int
    timestamp: datetime = field(default_factory=datetime.utcnow)
    is_valid: bool = False

    def __repr__(self) -> str:
        return (
            f"PlateDetection(track_id={self.track_id}, "
            f"plate='{self.plate_number}', "
            f"conf={self.confidence:.2f}, "
            f"valid={self.is_valid})"
        )


@dataclass
class ANPRResult:
    """
    Batch ANPR output for a single processed frame.

    Attributes:
        frame_index:    Frame number this result belongs to.
        timestamp:      Wall-clock time of processing.
        detections:     All plate reads attempted in this frame.
        frame_width:    Width of the source frame (pixels).
        frame_height:   Height of the source frame (pixels).
    """
    frame_index: int
    timestamp: datetime = field(default_factory=datetime.utcnow)
    detections: List[PlateDetection] = field(default_factory=list)
    frame_width: int = 0
    frame_height: int = 0

    @property
    def valid_detections(self) -> List[PlateDetection]:
        """Only plate reads that passed format validation."""
        return [d for d in self.detections if d.is_valid]

    @property
    def best_detection(self) -> Optional[PlateDetection]:
        """Highest-confidence valid detection in this frame, or None."""
        valids = self.valid_detections
        return max(valids, key=lambda d: d.confidence) if valids else None

    def __repr__(self) -> str:
        return (
            f"ANPRResult(frame={self.frame_index}, "
            f"total={len(self.detections)}, "
            f"valid={len(self.valid_detections)})"
        )
