"""
ByteTrack Multi-Object Tracker Module — Milestone 4
===================================================
Assigns persistent track IDs to detected vehicles across frames using
two-stage IoU association and Kalman filter state estimation.
"""

import itertools
import logging
from typing import List, Optional, Tuple
import numpy as np

from vision.detection.datatypes import BoundingBox, Detection
from .datatypes import Track, TrackState
from .kalman import KalmanFilter
from .matching import iou_distance, linear_assignment

logger = logging.getLogger(__name__)


class STrack:
    """
    Internal single-object track state maintained by the tracker.
    """
    _count_generator = itertools.count(1)

    shared_kalman = KalmanFilter()

    def __init__(self, detection: Detection):
        self.track_id = next(self._count_generator)
        self.class_id = detection.class_id
        self.class_name = detection.class_name
        self.confidence = detection.confidence

        # Bounding box coordinates [x1, y1, x2, y2]
        self._tlbr = np.array([
            detection.bbox.x1,
            detection.bbox.y1,
            detection.bbox.x2,
            detection.bbox.y2
        ], dtype=np.float32)

        # Kalman state
        self.mean: Optional[np.ndarray] = None
        self.covariance: Optional[np.ndarray] = None

        self.state = TrackState.NEW
        self.is_activated = False

        self.age = 0
        self.hits = 0
        self.time_since_update = 0
        self.history: List[Tuple[int, int]] = []
        self.start_frame = 0
        self.frame_id = 0

    @classmethod
    def reset_counter(cls, start: int = 1):
        """Reset the global track ID generator."""
        cls._count_generator = itertools.count(start)

    @property
    def tlbr(self) -> np.ndarray:
        """Returns [x1, y1, x2, y2] bounding box."""
        return self._tlbr

    @property
    def bbox(self) -> BoundingBox:
        """Returns a BoundingBox dataclass."""
        x1, y1, x2, y2 = map(int, self._tlbr)
        return BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2)

    def to_xyah(self) -> np.ndarray:
        """Convert [x1, y1, x2, y2] to [center_x, center_y, aspect_ratio, height]."""
        w = self._tlbr[2] - self._tlbr[0]
        h = self._tlbr[3] - self._tlbr[1]
        cx = self._tlbr[0] + w / 2.0
        cy = self._tlbr[1] + h / 2.0
        aspect = w / max(1.0, h)
        return np.array([cx, cy, aspect, h], dtype=np.float32)

    @staticmethod
    def xyah_to_tlbr(xyah: np.ndarray) -> np.ndarray:
        """Convert [center_x, center_y, aspect_ratio, height] to [x1, y1, x2, y2]."""
        cx, cy, aspect, h = xyah
        w = aspect * h
        x1 = cx - w / 2.0
        y1 = cy - h / 2.0
        x2 = cx + w / 2.0
        y2 = cy + h / 2.0
        return np.array([x1, y1, x2, y2], dtype=np.float32)

    def activate(self, frame_id: int):
        """Start a new track from detection."""
        self.mean, self.covariance = self.shared_kalman.initiate(self.to_xyah())
        self.state = TrackState.ACTIVE
        self.is_activated = True
        self.age = 1
        self.hits = 1
        self.time_since_update = 0
        self.start_frame = frame_id
        self.frame_id = frame_id
        self.history.append(self.bbox.center)

    def re_activate(self, new_detection: Detection, frame_id: int):
        """Re-activate a lost track with a new detection."""
        self._tlbr = np.array([
            new_detection.bbox.x1,
            new_detection.bbox.y1,
            new_detection.bbox.x2,
            new_detection.bbox.y2
        ], dtype=np.float32)
        self.confidence = new_detection.confidence
        self.mean, self.covariance = self.shared_kalman.update(
            self.mean, self.covariance, self.to_xyah()
        )
        self.state = TrackState.ACTIVE
        self.is_activated = True
        self.hits += 1
        self.time_since_update = 0
        self.frame_id = frame_id
        self.history.append(self.bbox.center)

    def update(self, new_detection: Detection, frame_id: int):
        """Update an active track with a new matched detection."""
        self._tlbr = np.array([
            new_detection.bbox.x1,
            new_detection.bbox.y1,
            new_detection.bbox.x2,
            new_detection.bbox.y2
        ], dtype=np.float32)
        self.confidence = new_detection.confidence
        self.mean, self.covariance = self.shared_kalman.update(
            self.mean, self.covariance, self.to_xyah()
        )
        self.state = TrackState.ACTIVE
        self.is_activated = True
        self.hits += 1
        self.time_since_update = 0
        self.frame_id = frame_id
        self.history.append(self.bbox.center)

    def predict(self):
        """Predict next bounding box using Kalman Filter."""
        if self.mean is not None and self.covariance is not None:
            self.mean, self.covariance = self.shared_kalman.predict(self.mean, self.covariance)
            # Update tlbr from predicted mean
            self._tlbr = self.xyah_to_tlbr(self.mean[:4])
        self.age += 1
        self.time_since_update += 1

    def mark_lost(self):
        """Mark track as lost."""
        self.state = TrackState.LOST

    def mark_removed(self):
        """Mark track as removed."""
        self.state = TrackState.REMOVED

    def to_track(self) -> Track:
        """Convert internal STrack to public Track dataclass."""
        return Track(
            track_id=self.track_id,
            bbox=self.bbox,
            class_id=self.class_id,
            class_name=self.class_name,
            confidence=float(self.confidence),
            state=self.state,
            age=self.age,
            hits=self.hits,
            time_since_update=self.time_since_update,
            history=list(self.history)
        )


class ByteTracker:
    """
    ByteTrack Multi-Object Tracker for Vehicles.
    
    Associates high-confidence detections first, followed by low-confidence
    detections to recover occluded / blurred vehicles without false positives.
    """

    def __init__(
        self,
        track_thresh: float = 0.5,
        low_thresh: float = 0.1,
        match_thresh: float = 0.8,
        max_lost_frames: int = 30,
        min_hits_to_activate: int = 1
    ):
        """
        Args:
            track_thresh: Minimum confidence to consider detection high-score (D_high).
            low_thresh: Minimum confidence to consider detection low-score (D_low).
            match_thresh: Maximum IoU distance (1 - IoU) for valid association.
            max_lost_frames: Buffer frames before permanently removing lost tracks.
            min_hits_to_activate: Minimum number of matched frames before a track is active.
        """
        self.track_thresh = track_thresh
        self.low_thresh = low_thresh
        self.match_thresh = match_thresh
        self.max_lost_frames = max_lost_frames
        self.min_hits_to_activate = min_hits_to_activate

        self.tracked_tracks: List[STrack] = []
        self.lost_tracks: List[STrack] = []
        self.removed_tracks: List[STrack] = []

        self.frame_id = 0

    def reset(self):
        """Clear all active, lost, and removed tracks."""
        self.tracked_tracks = []
        self.lost_tracks = []
        self.removed_tracks = []
        self.frame_id = 0
        STrack.reset_counter()

    def update(
        self,
        detections: List[Detection],
        frame_id: Optional[int] = None
    ) -> List[Track]:
        """
        Process a new frame's detections and return active confirmed tracks.

        Args:
            detections: List of Detection objects from YOLODetector.
            frame_id: Optional frame counter. If not provided, increments internally.

        Returns:
            List of confirmed active Track objects with persistent IDs.
        """
        if frame_id is not None:
            self.frame_id = frame_id
        else:
            self.frame_id += 1

        # ── 1. Split detections into high-score and low-score sets ─────────────
        det_high: List[Detection] = []
        det_low: List[Detection] = []

        for det in detections:
            if det.confidence >= self.track_thresh:
                det_high.append(det)
            elif det.confidence >= self.low_thresh:
                det_low.append(det)

        # ── 2. Predict next positions for all existing tracks ───────────────────
        all_active_pool = [t for t in self.tracked_tracks if t.state == TrackState.ACTIVE]
        for track in self.tracked_tracks:
            track.predict()
        for track in self.lost_tracks:
            track.predict()

        # ── 3. First Association: Active & Lost tracks with D_high ─────────────
        track_pool = self.tracked_tracks + self.lost_tracks
        d_high_boxes = np.array([
            [d.bbox.x1, d.bbox.y1, d.bbox.x2, d.bbox.y2] for d in det_high
        ], dtype=np.float32) if len(det_high) > 0 else np.empty((0, 4), dtype=np.float32)

        pool_boxes = np.array([t.tlbr for t in track_pool], dtype=np.float32) if len(track_pool) > 0 else np.empty((0, 4), dtype=np.float32)

        cost_matrix = iou_distance(pool_boxes, d_high_boxes)
        matches_1, unmatched_tracks_1_idx, unmatched_det_high_idx = linear_assignment(
            cost_matrix, thresh=self.match_thresh
        )

        matched_tracks: List[STrack] = []
        unmatched_tracks_1 = [track_pool[i] for i in unmatched_tracks_1_idx]

        for r, c in matches_1:
            track = track_pool[r]
            det = det_high[c]
            if track.state == TrackState.ACTIVE:
                track.update(det, self.frame_id)
                matched_tracks.append(track)
            else:
                track.re_activate(det, self.frame_id)
                matched_tracks.append(track)

        # ── 4. Second Association: Unmatched Active tracks with D_low ───────────
        unmatched_active = [t for t in unmatched_tracks_1 if t.state == TrackState.ACTIVE]
        d_low_boxes = np.array([
            [d.bbox.x1, d.bbox.y1, d.bbox.x2, d.bbox.y2] for d in det_low
        ], dtype=np.float32) if len(det_low) > 0 else np.empty((0, 4), dtype=np.float32)

        unmatched_active_boxes = np.array([t.tlbr for t in unmatched_active], dtype=np.float32) if len(unmatched_active) > 0 else np.empty((0, 4), dtype=np.float32)

        cost_matrix_2 = iou_distance(unmatched_active_boxes, d_low_boxes)
        matches_2, unmatched_active_2_idx, _ = linear_assignment(
            cost_matrix_2, thresh=self.match_thresh
        )

        for r, c in matches_2:
            track = unmatched_active[r]
            det = det_low[c]
            track.update(det, self.frame_id)
            matched_tracks.append(track)

        # ── 5. Unmatched tracks become LOST ─────────────────────────────────────
        unmatched_tracks_final = [unmatched_active[i] for i in unmatched_active_2_idx]
        for track in unmatched_tracks_final:
            if track.state != TrackState.LOST:
                track.mark_lost()

        # ── 6. Initialize new tracks from unmatched high-confidence detections ──
        unmatched_det_high = [det_high[i] for i in unmatched_det_high_idx]
        new_tracks: List[STrack] = []
        for det in unmatched_det_high:
            new_track = STrack(det)
            new_track.activate(self.frame_id)
            new_tracks.append(new_track)

        # ── 7. Update Track State Collections ──────────────────────────────────
        current_tracked = [t for t in matched_tracks if t.state == TrackState.ACTIVE] + new_tracks
        current_lost = [t for t in (self.lost_tracks + unmatched_tracks_final) if t not in matched_tracks and t.state == TrackState.LOST]

        # Filter out tracks that timed out (lost > max_lost_frames)
        survived_lost: List[STrack] = []
        for track in current_lost:
            if (self.frame_id - track.frame_id) > self.max_lost_frames:
                track.mark_removed()
                self.removed_tracks.append(track)
            else:
                survived_lost.append(track)

        self.tracked_tracks = current_tracked
        self.lost_tracks = survived_lost

        # ── 8. Return active confirmed Track dataclasses ────────────────────────
        active_output: List[Track] = []
        for t in self.tracked_tracks:
            if t.state == TrackState.ACTIVE and t.hits >= self.min_hits_to_activate:
                active_output.append(t.to_track())

        return active_output
