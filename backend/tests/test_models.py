"""
vFinder — Database ORM Models Tests (Milestone 6)
=================================================
Comprehensive unit tests for SQLAlchemy ORM models: Camera, ParkingZone,
Vehicle, ParkingSession, TrackingEvent, and their relational integrity.
"""

from datetime import datetime, timezone
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models import Camera, ParkingSession, ParkingZone, TrackingEvent, Vehicle


@pytest.fixture
def db_session():
    """Create an isolated in-memory SQLite database for testing models."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)


class TestCameraModel:

    def test_create_camera(self, db_session):
        """Test Camera instantiation and persistence."""
        camera = Camera(
            id="cam_test_01",
            name="Main Gate Camera",
            location="Floor 1 Entrance",
            stream_url="rtsp://192.168.1.100:554/live",
            fps=25.0,
            resolution="1920x1080",
            is_active=True
        )
        db_session.add(camera)
        db_session.commit()

        retrieved = db_session.query(Camera).filter(Camera.id == "cam_test_01").first()
        assert retrieved is not None
        assert retrieved.name == "Main Gate Camera"
        assert retrieved.fps == 25.0
        assert retrieved.is_active is True
        assert retrieved.created_at is not None
        assert "<Camera(id='cam_test_01'" in repr(retrieved)


class TestParkingZoneModel:

    def test_create_parking_zone_and_relationship(self, db_session):
        """Test ParkingZone creation and association with Camera."""
        camera = Camera(
            id="cam_01",
            name="North Gate",
            location="North Lot",
            stream_url="data/videos/test.mp4"
        )
        db_session.add(camera)
        db_session.commit()

        zone = ParkingZone(
            id="zone_a1",
            name="Zone A - Slot 1",
            camera_id=camera.id,
            polygon_coords=[[100.0, 200.0], [300.0, 200.0], [300.0, 400.0], [100.0, 400.0]],
            capacity=1,
            zone_type="ev",
            floor_number=1,
            section="A",
            is_occupied=False
        )
        db_session.add(zone)
        db_session.commit()

        retrieved_zone = db_session.query(ParkingZone).filter(ParkingZone.id == "zone_a1").first()
        assert retrieved_zone is not None
        assert retrieved_zone.camera.id == "cam_01"
        assert len(retrieved_zone.polygon_coords) == 4
        assert retrieved_zone.zone_type == "ev"

        # Check reverse relationship
        retrieved_cam = db_session.query(Camera).filter(Camera.id == "cam_01").first()
        assert len(retrieved_cam.zones) == 1
        assert retrieved_cam.zones[0].id == "zone_a1"


class TestVehicleModel:

    def test_create_vehicle(self, db_session):
        """Test Vehicle creation with unique license plate."""
        vehicle = Vehicle(
            plate_number="MH12DE1234",
            vehicle_type="car",
            color="Silver",
            make_model="Honda Civic",
            is_active=True
        )
        db_session.add(vehicle)
        db_session.commit()

        retrieved = db_session.query(Vehicle).filter(Vehicle.plate_number == "MH12DE1234").first()
        assert retrieved is not None
        assert retrieved.vehicle_type == "car"
        assert retrieved.color == "Silver"
        assert retrieved.is_active is True
        assert len(retrieved.id) == 36  # UUID length


class TestParkingSessionModel:

    def test_create_session_lifecycle(self, db_session):
        """Test full parking stay session from active to completed."""
        camera = Camera(id="cam_01", name="Cam 1", location="Lot A", stream_url="rtsp://...")
        zone = ParkingZone(
            id="z_01",
            name="Zone 1",
            camera_id="cam_01",
            polygon_coords=[[0, 0], [10, 0], [10, 10], [0, 10]]
        )
        vehicle = Vehicle(plate_number="DL01AA0001", vehicle_type="car")

        db_session.add_all([camera, zone, vehicle])
        db_session.commit()

        now = datetime.now(timezone.utc)
        session = ParkingSession(
            vehicle_id=vehicle.id,
            zone_id=zone.id,
            camera_id=camera.id,
            track_id=42,
            entry_time=now,
            status="active",
            confidence=0.95,
            last_anchor_point=[5, 10]
        )
        db_session.add(session)
        db_session.commit()

        # Query active session
        active_sess = db_session.query(ParkingSession).filter(
            ParkingSession.status == "active"
        ).first()
        assert active_sess is not None
        assert active_sess.vehicle.plate_number == "DL01AA0001"
        assert active_sess.zone.name == "Zone 1"
        assert active_sess.track_id == 42

        # Complete the session
        active_sess.status = "completed"
        active_sess.exit_time = datetime.now(timezone.utc)
        db_session.commit()

        completed_sess = db_session.query(ParkingSession).filter(
            ParkingSession.status == "completed"
        ).first()
        assert completed_sess.exit_time is not None


class TestTrackingEventModel:

    def test_create_tracking_event(self, db_session):
        """Test logging frame-by-frame tracking observations."""
        camera = Camera(id="cam_01", name="Cam 1", location="Lot A", stream_url="rtsp://...")
        vehicle = Vehicle(plate_number="DL01AA0001", vehicle_type="car")
        db_session.add_all([camera, vehicle])
        db_session.commit()

        session = ParkingSession(
            vehicle_id=vehicle.id,
            camera_id=camera.id,
            entry_time=datetime.now(timezone.utc)
        )
        db_session.add(session)
        db_session.commit()

        event = TrackingEvent(
            session_id=session.id,
            track_id=10,
            camera_id=camera.id,
            frame_index=150,
            frame_timestamp=datetime.now(timezone.utc),
            bbox={"x1": 50, "y1": 100, "x2": 150, "y2": 200},
            confidence=0.92
        )
        db_session.add(event)
        db_session.commit()

        retrieved_event = db_session.query(TrackingEvent).filter(
            TrackingEvent.track_id == 10
        ).first()
        assert retrieved_event is not None
        assert retrieved_event.bbox["x1"] == 50
        assert retrieved_event.session.vehicle.plate_number == "DL01AA0001"


class TestCascadeDeletions:

    def test_cascade_delete_camera(self, db_session):
        """Deleting a camera should cascade-delete its zones and tracking events."""
        camera = Camera(id="cam_del", name="Delete Me", location="Test", stream_url="rtsp://...")
        zone = ParkingZone(
            id="z_del", name="Zone Del", camera_id="cam_del",
            polygon_coords=[[0, 0], [10, 0], [10, 10], [0, 10]]
        )
        db_session.add_all([camera, zone])
        db_session.commit()

        # Delete camera
        db_session.delete(camera)
        db_session.commit()

        assert db_session.query(ParkingZone).filter(ParkingZone.id == "z_del").first() is None
