"""
vFinder — Database Seed Script
==============================
Populates the database with initial sample data (cameras, zones, vehicles, active sessions)
for immediate manual testing in the frontend UI.
"""

import logging
from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.models.camera import Camera
from app.models.zone import ParkingZone
from app.models.vehicle import Vehicle
from app.models.session import ParkingSession
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("seed")


def seed_database():
    """Seed sample data into the database."""
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Cameras
        cam1 = db.query(Camera).filter(Camera.id == "cam_01").first()
        if not cam1:
            cam1 = Camera(
                id="cam_01",
                name="Main Entrance Cam 1",
                location="North Gate",
                stream_url="rtsp://192.168.1.101/live",
                fps=30,
                resolution="1920x1080",
                is_active=True,
            )
            db.add(cam1)

        cam2 = db.query(Camera).filter(Camera.id == "cam_02").first()
        if not cam2:
            cam2 = Camera(
                id="cam_02",
                name="West Wing Cam 2",
                location="West Wing",
                stream_url="rtsp://192.168.1.102/live",
                fps=30,
                resolution="1920x1080",
                is_active=True,
            )
            db.add(cam2)

        db.commit()

        # 2. Zones
        zones_data = [
            {
                "id": "zone_a1",
                "name": "Zone A - Slot 1",
                "camera_id": "cam_01",
                "polygon_coords": [[100.0, 300.0], [300.0, 300.0], [320.0, 500.0], [80.0, 500.0]],
                "capacity": 1,
                "zone_type": "standard",
                "floor_number": 1,
                "section": "A",
                "is_occupied": True,
            },
            {
                "id": "zone_a2",
                "name": "Zone A - Slot 2",
                "camera_id": "cam_01",
                "polygon_coords": [[350.0, 300.0], [550.0, 300.0], [570.0, 500.0], [330.0, 500.0]],
                "capacity": 1,
                "zone_type": "standard",
                "floor_number": 1,
                "section": "A",
                "is_occupied": False,
            },
            {
                "id": "zone_ev1",
                "name": "Zone EV - Fast Charge",
                "camera_id": "cam_01",
                "polygon_coords": [[600.0, 300.0], [800.0, 300.0], [820.0, 500.0], [580.0, 500.0]],
                "capacity": 1,
                "zone_type": "ev",
                "floor_number": 1,
                "section": "EV",
                "is_occupied": True,
            },
            {
                "id": "zone_b1",
                "name": "Zone B - West Slot 1",
                "camera_id": "cam_02",
                "polygon_coords": [[150.0, 200.0], [400.0, 200.0], [420.0, 450.0], [130.0, 450.0]],
                "capacity": 1,
                "zone_type": "handicap",
                "floor_number": 1,
                "section": "B",
                "is_occupied": False,
            },
        ]

        for z_data in zones_data:
            existing = db.query(ParkingZone).filter(ParkingZone.id == z_data["id"]).first()
            if not existing:
                zone = ParkingZone(**z_data)
                db.add(zone)

        db.commit()

        # 3. Vehicles
        v1 = db.query(Vehicle).filter(Vehicle.plate_number == "MH12AB1234").first()
        if not v1:
            v1 = Vehicle(
                plate_number="MH12AB1234",
                vehicle_type="car",
                color="White",
                make_model="Toyota Fortuner",
                is_active=True,
            )
            db.add(v1)

        v2 = db.query(Vehicle).filter(Vehicle.plate_number == "DL02C1234").first()
        if not v2:
            v2 = Vehicle(
                plate_number="DL02C1234",
                vehicle_type="car",
                color="Blue",
                make_model="Tata Nexon EV",
                is_active=True,
            )
            db.add(v2)

        v3 = db.query(Vehicle).filter(Vehicle.plate_number == "KA03MM8888").first()
        if not v3:
            v3 = Vehicle(
                plate_number="KA03MM8888",
                vehicle_type="car",
                color="Silver",
                make_model="Honda City",
                is_active=True,
            )
            db.add(v3)

        db.commit()

        # 4. Sessions
        # Active session 1
        s1 = db.query(ParkingSession).filter(ParkingSession.vehicle_id == v1.id, ParkingSession.status == "active").first()
        if not s1:
            s1 = ParkingSession(
                vehicle_id=v1.id,
                camera_id="cam_01",
                zone_id="zone_a1",
                track_id=101,
                status="active",
                confidence=0.96,
                last_anchor_point=[200, 400],
                entry_time=datetime.now(timezone.utc),
            )
            db.add(s1)

        # Active session 2 (EV)
        s2 = db.query(ParkingSession).filter(ParkingSession.vehicle_id == v2.id, ParkingSession.status == "active").first()
        if not s2:
            s2 = ParkingSession(
                vehicle_id=v2.id,
                camera_id="cam_01",
                zone_id="zone_ev1",
                track_id=102,
                status="active",
                confidence=0.98,
                last_anchor_point=[700, 400],
                entry_time=datetime.now(timezone.utc),
            )
            db.add(s2)

        # Completed session for v3
        s3 = db.query(ParkingSession).filter(ParkingSession.vehicle_id == v3.id).first()
        if not s3:
            s3 = ParkingSession(
                vehicle_id=v3.id,
                camera_id="cam_01",
                zone_id="zone_a2",
                track_id=99,
                status="completed",
                confidence=0.91,
                last_anchor_point=[450, 400],
                entry_time=datetime.now(timezone.utc),
                exit_time=datetime.now(timezone.utc),
            )
            db.add(s3)

        db.commit()
        logger.info("Successfully seeded database with cameras, zones, vehicles, and sessions.")

    except Exception as e:
        db.rollback()
        logger.error(f"Error seeding database: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
