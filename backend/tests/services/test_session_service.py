"""
vFinder — Parking Session Service Tests (Milestone 7)
=====================================================
Unit tests for ParkingSessionService, track observation ingestion,
zone occupancy synchronization, and session timeout management.
"""

from datetime import datetime, timedelta, timezone
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.camera import Camera
from app.models.zone import ParkingZone
from app.services.session_service import ParkingSessionService
from app.services.vehicle_service import VehicleService
from app.services.zone_service import ParkingZoneService


@pytest.fixture
def db_session():
    """Isolated in-memory SQLite database session."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = TestingSession()

    # Pre-populate test camera and parking zones
    cam = Camera(id="cam_01", name="Cam 1", location="Lot A", stream_url="rtsp://...")
    z1 = ParkingZone(
        id="zone_a1", name="Zone A1", camera_id="cam_01",
        polygon_coords=[[0, 0], [10, 0], [10, 10], [0, 10]],
        capacity=1, is_occupied=False
    )
    z2 = ParkingZone(
        id="zone_a2", name="Zone A2", camera_id="cam_01",
        polygon_coords=[[20, 0], [30, 0], [30, 10], [20, 10]],
        capacity=1, is_occupied=False
    )
    session.add_all([cam, z1, z2])
    session.commit()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)


class TestParkingSessionService:

    def test_session_lifecycle_and_zone_occupancy(self, db_session):
        """Test session creation, zone change, and completion with occupancy updates."""
        vehicle = VehicleService.get_or_create(db=db_session, plate_number="MH12AB1234")

        # 1. Create session in zone_a1
        session = ParkingSessionService.create_session(
            db=db_session,
            vehicle_id=vehicle.id,
            camera_id="cam_01",
            zone_id="zone_a1",
            track_id=1
        )
        assert session.status == "active"
        assert session.zone_id == "zone_a1"

        # Check zone_a1 is occupied
        z1 = ParkingZoneService.get_by_id(db_session, "zone_a1")
        assert z1.is_occupied is True

        # 2. Move vehicle to zone_a2
        updated_session = ParkingSessionService.update_session_position(
            db=db_session,
            session_id=session.id,
            zone_id="zone_a2",
            anchor_point=[25, 5]
        )
        assert updated_session.zone_id == "zone_a2"

        # Check zone_a1 is now FREE, zone_a2 is OCCUPIED
        db_session.refresh(z1)
        z2 = ParkingZoneService.get_by_id(db_session, "zone_a2")
        assert z1.is_occupied is False
        assert z2.is_occupied is True

        # 3. Close session (vehicle exits)
        closed = ParkingSessionService.close_session(db=db_session, session_id=session.id)
        assert closed.status == "completed"
        assert closed.exit_time is not None

        # Check zone_a2 is now FREE
        db_session.refresh(z2)
        assert z2.is_occupied is False

    def test_process_track_observation_flow(self, db_session):
        """
        Test end-to-end processing of vision track observations:
        1. Anonymous track sighting -> session + temporary vehicle created
        2. Zone entry -> zone occupied
        3. OCR plate detected -> vehicle record updated with license plate
        """
        # Step 1: Track 101 sighted with no plate
        sess1 = ParkingSessionService.process_track_observation(
            db=db_session,
            camera_id="cam_01",
            track_id=101,
            bbox={"x1": 100, "y1": 100, "x2": 200, "y2": 200},
            zone_id=None,
            anchor_point=[150, 200],
            vehicle_type="car"
        )
        assert sess1.status == "active"
        assert sess1.track_id == 101
        assert sess1.vehicle.plate_number is None

        # Step 2: Track moves into zone_a1
        sess2 = ParkingSessionService.process_track_observation(
            db=db_session,
            camera_id="cam_01",
            track_id=101,
            bbox={"x1": 5, "y1": 5, "x2": 10, "y2": 10},
            zone_id="zone_a1",
            anchor_point=[7, 10]
        )
        assert sess2.id == sess1.id
        assert sess2.zone_id == "zone_a1"

        z1 = ParkingZoneService.get_by_id(db_session, "zone_a1")
        assert z1.is_occupied is True

        # Step 3: ANPR recognizes license plate "KA01XY8888"
        sess3 = ParkingSessionService.process_track_observation(
            db=db_session,
            camera_id="cam_01",
            track_id=101,
            bbox={"x1": 5, "y1": 5, "x2": 10, "y2": 10},
            zone_id="zone_a1",
            anchor_point=[7, 10],
            plate_number="KA01XY8888"
        )
        assert sess3.id == sess1.id
        assert sess3.vehicle.plate_number == "KA01XY8888"

        # Verify lookup by plate returns this active session
        found = ParkingSessionService.get_active_session_by_plate(db_session, "KA01XY8888")
        assert found is not None
        assert found.id == sess1.id
        assert found.zone.name == "Zone A1"

    def test_timeout_lost_sessions(self, db_session):
        """Test that stale active sessions are marked lost and release zones."""
        vehicle = VehicleService.get_or_create(db=db_session, plate_number="MH04ZZ0001")
        session = ParkingSessionService.create_session(
            db=db_session,
            vehicle_id=vehicle.id,
            camera_id="cam_01",
            zone_id="zone_a1",
            track_id=500
        )

        # Artificially backdate updated_at by 30 minutes
        stale_time = datetime.now(timezone.utc) - timedelta(minutes=30)
        session.updated_at = stale_time
        db_session.commit()

        # Timeout check with 15 minutes threshold
        timed_out_count = ParkingSessionService.timeout_lost_sessions(db=db_session, timeout_minutes=15)
        assert timed_out_count == 1

        db_session.refresh(session)
        assert session.status == "lost"
        assert session.exit_time is not None

        # Zone should be freed
        z1 = ParkingZoneService.get_by_id(db_session, "zone_a1")
        assert z1.is_occupied is False
