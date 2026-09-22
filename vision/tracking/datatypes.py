"""
Datatypes for the Tracking Module — Milestone 4
===============================================
Structured objects representing tracking states, single vehicle tracks,
and trajectory history.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Tuple

from vision.detection.datatypes import BoundingBox


class TrackState(int, Enum):
    """
    Lifecycle state of a tracked vehicle.
    """
    NEW = 0        # Newly created track, awaiting confirmation
    ACTIVE = 1     # Confirmed active track with consistent detections
    LOST = 2       # Temporarily unmatched/lost (within retention window)
    REMOVED = 3    # Permanently discarded (exited scene or timed out)


@dataclass
class Track:
    """
    Represents a tracked vehicle across frames.
    """
    track_id: int
    bbox: BoundingBox
    class_id: int
    class_name: str
    confidence: float
    state: TrackState = TrackState.NEW
    age: int = 1
    hits: int = 1
    time_since_update: int = 0
    history: List[Tuple[int, int]] = field(default_factory=list)

    @property
    def center(self) -> Tuple[int, int]:
        """Returns the (x, y) center coordinate of the vehicle's bounding box."""
        return self.bbox.center

    @property
    def is_active(self) -> bool:
        """True if track is currently active."""
        return self.state == TrackState.ACTIVE

    @property
    def is_confirmed(self) -> bool:
        """True if the track is active and has received sufficient detection confirmations."""
        return self.state == TrackState.ACTIVE and self.hits >= 1
