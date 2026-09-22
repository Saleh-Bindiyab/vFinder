"""
vFinder — Parking Zone Mapping Tests (Milestone 5)
==================================================
Comprehensive unit tests for 2D polygon geometry, point-in-polygon tests,
ZoneMapper spatial assignment, multi-camera isolation, and JSON persistence.
"""

import os
import tempfile
import pytest

from vision.detection.datatypes import BoundingBox
from vision.tracking.datatypes import Track, TrackState
from vision.zone_mapping import (
    Zone,
    ZoneAssignment,
    ZoneMapper,
    point_in_polygon,
    polygon_area,
    polygon_centroid,
)


class TestGeometry:

    def test_point_in_polygon_convex(self):
        """Test point-in-polygon for a regular rectangular polygon."""
        rect = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)]

        # Inside
        assert point_in_polygon((50.0, 50.0), rect) is True
        assert point_in_polygon((10.0, 90.0), rect) is True

        # Outside
        assert point_in_polygon((-10.0, 50.0), rect) is False
        assert point_in_polygon((150.0, 50.0), rect) is False
        assert point_in_polygon((50.0, 110.0), rect) is False

        # On Edge and Corner (include_edge=True)
        assert point_in_polygon((0.0, 50.0), rect, include_edge=True) is True
        assert point_in_polygon((0.0, 0.0), rect, include_edge=True) is True

    def test_point_in_polygon_concave_l_shape(self):
        """Test point-in-polygon for a non-convex L-shaped polygon."""
        # L-shaped polygon
        l_shape = [
            (0.0, 0.0), (50.0, 0.0), (50.0, 50.0),
            (100.0, 50.0), (100.0, 100.0), (0.0, 100.0)
        ]

        # In the lower-left base of L
        assert point_in_polygon((25.0, 25.0), l_shape) is True
        # In the right extension of L
        assert point_in_polygon((75.0, 75.0), l_shape) is True
        # In the cut-out corner (outside)
        assert point_in_polygon((75.0, 25.0), l_shape) is False

    def test_polygon_area_and_centroid(self):
        """Test polygon area and centroid calculations."""
        # 100x100 square
        square = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)]
        assert pytest.approx(polygon_area(square)) == 10000.0

        cx, cy = polygon_centroid(square)
        assert pytest.approx(cx) == 50.0
        assert pytest.approx(cy) == 50.0


class TestZoneDatatypes:

    def test_zone_validation_and_dict_serialization(self):
        """Test Zone instantiation, vertex validation, and dictionary conversion."""
        # Invalid polygon with < 3 vertices
        with pytest.raises(ValueError):
            Zone(zone_id="z_bad", name="Bad Zone", polygon=[(0.0, 0.0), (10.0, 10.0)])

        zone = Zone(
            zone_id="zone_a1",
            name="Zone A1",
            polygon=[(0, 0), (100, 0), (100, 100), (0, 100)],
            camera_id="cam_01",
            capacity=1,
            zone_type="ev"
        )
        assert zone.zone_id == "zone_a1"
        assert zone.camera_id == "cam_01"

        # Round-trip serialization
        z_dict = zone.to_dict()
        reconstructed = Zone.from_dict(z_dict)
        assert reconstructed.zone_id == zone.zone_id
        assert reconstructed.name == zone.name
        assert reconstructed.polygon == zone.polygon
        assert reconstructed.zone_type == "ev"

    def test_zone_assignment_properties(self):
        """Test ZoneAssignment helper flags."""
        assigned = ZoneAssignment(
            track_id=1,
            zone_id="zone_a1",
            zone_name="Zone A1",
            anchor_point=(50, 100)
        )
        assert assigned.has_zone is True

        unassigned = ZoneAssignment(
            track_id=2,
            zone_id=None,
            zone_name=None,
            anchor_point=(500, 500),
            is_assigned=False
        )
        assert unassigned.has_zone is False


class TestZoneMapper:

    @pytest.fixture
    def sample_mapper(self) -> ZoneMapper:
        """Create a mapper populated with two distinct parking zones."""
        zone1 = Zone(
            zone_id="z_a1",
            name="Zone A1",
            polygon=[(100.0, 200.0), (300.0, 200.0), (300.0, 400.0), (100.0, 400.0)],
            camera_id="cam_01"
        )
        zone2 = Zone(
            zone_id="z_a2",
            name="Zone A2",
            polygon=[(400.0, 200.0), (600.0, 200.0), (600.0, 400.0), (400.0, 400.0)],
            camera_id="cam_01"
        )
        zone_cam2 = Zone(
            zone_id="z_b1",
            name="Zone B1",
            polygon=[(100.0, 200.0), (300.0, 200.0), (300.0, 400.0), (100.0, 400.0)],
            camera_id="cam_02"
        )
        return ZoneMapper(zones=[zone1, zone2, zone_cam2])

    def test_anchor_point_calculation(self):
        """Test anchor point coordinates calculation from BoundingBox."""
        bbox = BoundingBox(x1=100, y1=200, x2=200, y2=400)

        # bottom-center: cx = 150, y = 400
        assert ZoneMapper.get_anchor_point(bbox, anchor="bottom_center") == (150, 400)
        # center: cx = 150, cy = 300
        assert ZoneMapper.get_anchor_point(bbox, anchor="center") == (150, 300)
        # top-center: cx = 150, y = 200
        assert ZoneMapper.get_anchor_point(bbox, anchor="top_center") == (150, 200)

    def test_map_track_to_zone(self, sample_mapper):
        """Test assigning a vehicle track to a parking zone."""
        # Vehicle positioned with wheels in Zone A1 (cx=200, bottom=350)
        track_in_a1 = Track(
            track_id=42,
            bbox=BoundingBox(x1=150, y1=250, x2=250, y2=350),
            class_id=2,
            class_name="car",
            confidence=0.92,
            state=TrackState.ACTIVE
        )

        assignment = sample_mapper.map_track(track_in_a1, camera_id="cam_01")
        assert assignment.has_zone is True
        assert assignment.zone_id == "z_a1"
        assert assignment.zone_name == "Zone A1"
        assert assignment.track_id == 42

    def test_camera_id_filtering(self, sample_mapper):
        """Test that zone lookup respects camera_id isolation."""
        # A point at (200, 300) exists in both cam_01 (z_a1) and cam_02 (z_b1)
        zone_cam1 = sample_mapper.map_point((200.0, 300.0), camera_id="cam_01")
        assert zone_cam1 is not None
        assert zone_cam1.zone_id == "z_a1"

        zone_cam2 = sample_mapper.map_point((200.0, 300.0), camera_id="cam_02")
        assert zone_cam2 is not None
        assert zone_cam2.zone_id == "z_b1"

    def test_unassigned_track(self, sample_mapper):
        """Test that a track outside all parking zones returns an unassigned result."""
        track_in_driveway = Track(
            track_id=99,
            bbox=BoundingBox(x1=10, y1=10, x2=50, y2=50),
            class_id=2,
            class_name="car",
            confidence=0.85
        )
        assignment = sample_mapper.map_track(track_in_driveway, camera_id="cam_01")
        assert assignment.has_zone is False
        assert assignment.zone_id is None

    def test_occupancy_aggregation(self, sample_mapper):
        """Test calculating occupancy count per zone."""
        # 2 vehicles in z_a1, 0 in z_a2
        car1 = Track(
            track_id=1,
            bbox=BoundingBox(x1=120, y1=250, x2=200, y2=350),
            class_id=2,
            class_name="car",
            confidence=0.9
        )
        car2 = Track(
            track_id=2,
            bbox=BoundingBox(x1=210, y1=250, x2=290, y2=350),
            class_id=2,
            class_name="car",
            confidence=0.88
        )
        occupancy = sample_mapper.get_occupancy([car1, car2], camera_id="cam_01")
        assert occupancy["z_a1"] == 2
        assert occupancy["z_a2"] == 0

    def test_json_persistence(self, sample_mapper):
        """Test saving and loading zone mapper to/from JSON."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            sample_mapper.save_to_json(tmp_path)
            loaded_mapper = ZoneMapper.load_from_json(tmp_path)

            assert len(loaded_mapper.list_zones()) == len(sample_mapper.list_zones())
            assert loaded_mapper.get_zone("z_a1") is not None
            assert loaded_mapper.get_zone("z_a1").name == "Zone A1"
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_load_sample_zones_file(self):
        """Test that data/zones/sample_zones.json loads correctly."""
        project_root = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        sample_path = os.path.join(project_root, "data", "zones", "sample_zones.json")
        mapper = ZoneMapper.load_from_json(sample_path)

        assert len(mapper.list_zones()) >= 3
        assert mapper.get_zone("zone_a1") is not None
        assert mapper.get_zone("zone_ev1").zone_type == "ev"
