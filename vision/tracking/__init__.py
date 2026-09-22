"""
Vehicle Tracking Module — Milestone 4
======================================
ByteTrack Multi-Object Tracking implementation for persistent vehicle tracking.
"""

from .datatypes import Track, TrackState
from .kalman import KalmanFilter
from .matching import bbox_ious, iou_distance, linear_assignment
from .tracker import ByteTracker, STrack

__all__ = [
    "Track",
    "TrackState",
    "ByteTracker",
    "STrack",
    "KalmanFilter",
    "bbox_ious",
    "iou_distance",
    "linear_assignment",
]
