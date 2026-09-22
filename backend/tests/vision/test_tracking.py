"""
vFinder — Vision Tracking Tests (Milestone 4)
==============================================
Comprehensive test suite for KalmanFilter, IoU Matching, Datatypes,
and the ByteTrack multi-object tracking algorithm.
"""

import numpy as np
import pytest

from vision.detection.datatypes import BoundingBox, Detection
from vision.tracking import (
    ByteTracker,
    KalmanFilter,
    STrack,
    Track,
    TrackState,
    bbox_ious,
    iou_distance,
    linear_assignment,
)


class TestTrackingDatatypes:

    def test_track_properties(self):
        """Test Track dataclass properties."""
        bbox = BoundingBox(x1=100, y1=100, x2=200, y2=200)
        track = Track(
            track_id=1,
            bbox=bbox,
            class_id=2,
            class_name="car",
            confidence=0.85,
            state=TrackState.ACTIVE,
            age=5,
            hits=5,
            time_since_update=0,
            history=[(150, 150)]
        )

        assert track.track_id == 1
        assert track.center == (150, 150)
        assert track.is_active is True
        assert track.is_confirmed is True

    def test_track_state_enum(self):
        """Test TrackState enum values."""
        assert TrackState.NEW == 0
        assert TrackState.ACTIVE == 1
        assert TrackState.LOST == 2
        assert TrackState.REMOVED == 3


class TestKalmanFilter:

    def test_kalman_filter_lifecycle(self):
        """Test KalmanFilter initiation, prediction, and update steps."""
        kf = KalmanFilter()
        measurement = np.array([100.0, 150.0, 1.5, 50.0])  # cx, cy, aspect, h

        mean, cov = kf.initiate(measurement)
        assert mean.shape == (8,)
        assert cov.shape == (8, 8)
        assert np.allclose(mean[:4], measurement)

        # Predict
        pred_mean, pred_cov = kf.predict(mean, cov)
        assert pred_mean.shape == (8,)
        assert pred_cov.shape == (8, 8)

        # Update with a slightly displaced measurement
        new_measurement = np.array([105.0, 152.0, 1.5, 50.0])
        upd_mean, upd_cov = kf.update(pred_mean, pred_cov, new_measurement)
        assert upd_mean.shape == (8,)
        # Updated mean should move towards new measurement
        assert upd_mean[0] > 100.0


class TestMatching:

    def test_bbox_ious_exact_and_disjoint(self):
        """Test IoU calculation for identical, overlapping, and disjoint boxes."""
        box_a = np.array([[0, 0, 100, 100]], dtype=np.float32)
        box_b = np.array([[0, 0, 100, 100]], dtype=np.float32)  # Identical
        box_c = np.array([[200, 200, 300, 300]], dtype=np.float32)  # Disjoint
        box_d = np.array([[50, 0, 150, 100]], dtype=np.float32)  # 50% overlap

        # Exact match
        iou_exact = bbox_ious(box_a, box_b)
        assert np.isclose(iou_exact[0, 0], 1.0)

        # Disjoint
        iou_disjoint = bbox_ious(box_a, box_c)
        assert np.isclose(iou_disjoint[0, 0], 0.0)

        # 50% width overlap: intersection = 50*100 = 5000, union = 10000 + 10000 - 5000 = 15000 -> 1/3
        iou_overlap = bbox_ious(box_a, box_d)
        assert np.isclose(iou_overlap[0, 0], 5000.0 / 15000.0, atol=1e-3)

    def test_iou_distance(self):
        """Test cost matrix calculation (1 - IoU)."""
        box_a = np.array([[0, 0, 100, 100]], dtype=np.float32)
        box_b = np.array([[0, 0, 100, 100]], dtype=np.float32)
        cost = iou_distance(box_a, box_b)
        assert np.isclose(cost[0, 0], 0.0)

    def test_linear_assignment(self):
        """Test bipartite matching on cost matrix."""
        # 2 tracks vs 2 detections with diagonal perfect matches
        cost_matrix = np.array([
            [0.1, 0.9],
            [0.8, 0.05]
        ])
        matches, unmatched_a, unmatched_b = linear_assignment(cost_matrix, thresh=0.5)

        assert len(matches) == 2
        assert [0, 0] in matches.tolist()
        assert [1, 1] in matches.tolist()
        assert len(unmatched_a) == 0
        assert len(unmatched_b) == 0


class TestByteTracker:

    @pytest.fixture(autouse=True)
    def reset_tracker_ids(self):
        """Reset track IDs before each test."""
        STrack.reset_counter()

    def test_single_vehicle_trajectory_tracking(self):
        """Test that a vehicle moving across frames maintains a persistent track_id."""
        tracker = ByteTracker(track_thresh=0.5, match_thresh=0.8)

        # Simulate a car moving horizontally from x=50 to x=250 over 5 frames
        track_ids = []
        for i in range(5):
            x_offset = i * 40
            det = Detection(
                bbox=BoundingBox(x1=50 + x_offset, y1=100, x2=150 + x_offset, y2=200),
                class_id=2,
                class_name="car",
                confidence=0.9
            )
            tracks = tracker.update([det])
            assert len(tracks) == 1
            track_ids.append(tracks[0].track_id)

        # Persistent ID across all 5 frames
        assert len(set(track_ids)) == 1
        assert tracks[0].hits == 5
        assert len(tracks[0].history) == 5

    def test_multi_vehicle_tracking_no_id_switch(self):
        """Test multiple distinct vehicles tracked simultaneously without ID switching."""
        tracker = ByteTracker(track_thresh=0.5, match_thresh=0.8)

        # Vehicle 1 moves left-to-right at y=100; Vehicle 2 moves top-to-bottom at x=500
        for frame in range(4):
            det1 = Detection(
                bbox=BoundingBox(x1=50 + frame * 30, y1=100, x2=120 + frame * 30, y2=170),
                class_id=2,
                class_name="car",
                confidence=0.88
            )
            det2 = Detection(
                bbox=BoundingBox(x1=500, y1=50 + frame * 30, x2=570, y2=120 + frame * 30),
                class_id=7,
                class_name="truck",
                confidence=0.92
            )
            tracks = tracker.update([det1, det2])
            assert len(tracks) == 2

            v1_track = next(t for t in tracks if t.class_name == "car")
            v2_track = next(t for t in tracks if t.class_name == "truck")

            assert v1_track.track_id != v2_track.track_id

    def test_low_confidence_recovery_stage2_association(self):
        """
        Test ByteTrack's 2nd stage association:
        A low-confidence detection (e.g. temporary occlusion / blur) is matched
        to the existing active track rather than discarded or spawning a new ID.
        """
        tracker = ByteTracker(track_thresh=0.5, low_thresh=0.1, match_thresh=0.8)

        # Frame 1: High confidence detection (0.9)
        det_f1 = Detection(
            bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200),
            class_id=2,
            class_name="car",
            confidence=0.9
        )
        tracks_f1 = tracker.update([det_f1])
        assert len(tracks_f1) == 1
        initial_id = tracks_f1[0].track_id

        # Frame 2: Low confidence detection (0.25 - below track_thresh 0.5, but above low_thresh 0.1)
        det_f2 = Detection(
            bbox=BoundingBox(x1=105, y1=102, x2=205, y2=202),
            class_id=2,
            class_name="car",
            confidence=0.25
        )
        tracks_f2 = tracker.update([det_f2])
        assert len(tracks_f2) == 1
        assert tracks_f2[0].track_id == initial_id
        assert tracks_f2[0].hits == 2

    def test_track_loss_and_removal(self):
        """Test that missing detections cause track to transition to LOST and eventually REMOVED."""
        tracker = ByteTracker(track_thresh=0.5, max_lost_frames=3)

        # Frame 1: Start track
        det = Detection(
            bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200),
            class_id=2,
            class_name="car",
            confidence=0.9
        )
        tracks = tracker.update([det])
        assert len(tracks) == 1

        # Frame 2 to 4: No detections (track is lost)
        for _ in range(3):
            tracks = tracker.update([])
            assert len(tracks) == 0  # No active tracks returned
            assert len(tracker.lost_tracks) == 1

        # Frame 5: Exceeds max_lost_frames=3 -> removed
        tracks = tracker.update([])
        assert len(tracker.lost_tracks) == 0
        assert len(tracker.removed_tracks) == 1

    def test_tracker_reset(self):
        """Test tracker reset clears all tracks."""
        tracker = ByteTracker()
        det = Detection(
            bbox=BoundingBox(x1=100, y1=100, x2=200, y2=200),
            class_id=2,
            class_name="car",
            confidence=0.9
        )
        tracker.update([det])
        assert len(tracker.tracked_tracks) == 1

        tracker.reset()
        assert len(tracker.tracked_tracks) == 0
        assert len(tracker.lost_tracks) == 0
        assert len(tracker.removed_tracks) == 0
