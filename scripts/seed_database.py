"""
vFinder — Database Seeding Script (Milestone 6)
===============================================
Populates the database with initial cameras, parking zones,
sample vehicles, and parking sessions for development and testing.

Usage:
    python scripts/seed_database.py
"""

import json
import os
import sys
from datetime import datetime, timedelta, timezone

# Add backend directory to python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "backend"))

from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import Camera, ParkingSession, ParkingZone, TrackingEvent, Vehicle


def seed_database():
    """Seeds the database with test data."""
    print("Creating tables if they do not exist...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Check if already seeded
        existing_cam = db.query(Camera).first()
        if existing_cam:
            print("Database already contains data. Skipping seed.")
            return

        print("Seeding Cameras...")
        cam1 = Camera(
            id="cam_01",
            name="East Parking Gate Camera",
            location="East Lot, Pole #4",
            stream_url="data/videos/dummy_test.mp4",
            fps=30.0,
            resolution="1280x720",
            is_active=True
        )
        cam2 = Camera(
            id="cam_02",
            name="West Wing VIP Camera",
            location="West Underground Lot",
            stream_url="data/videos/dummy_test.mp4",
            fps=30.0,
            resolution="1280x720",
            is_active=True
        )
        db.add_all([cam1, cam2])
        db.flush()

        print("Seeding Parking Zones...")
        sample_zones_file = os.path.join(PROJECT_ROOT, "data", "zones", "sample_zones.json")
        if os.path.exists(sample_zones_file):
            with open(sample_zones_file, "r") as f:
                zones_data = json.load(f).get("zones", [])
            for zd in zones_data:
                zone = ParkingZone(
                    id=zd["zone_id"],
                    name=zd["name"],
                    camera_id=zd.get("camera_id", "cam_01"),
                    polygon_coords=zd["polygon"],
                    capacity=zd.get("capacity", 1),
                    zone_type=zd.get("zone_type", "standard"),
                    floor_number=zd.get("metadata", {}).get("floor", 1),
                    section=zd.get("metadata", {}).get("section", "A"),
                    is_occupied=False,
                    extra_metadata=zd.get("metadata", {})
                )
                db.add(zone)
            db.flush()

        print("Seeding Vehicles...")
        now = datetime.now(timezone.utc)
        v1 = Vehicle(
            plate_number="MH12AB1234",
            vehicle_type="car",
            color="White",
            make_model="Tesla Model 3",
            first_seen=now - timedelta(hours=2),
            last_seen=now - timedelta(minutes=5),
            is_active=True
        )
        v2 = Vehicle(
            plate_number="KA01MJ5678",
            vehicle_type="car",
            color="Black",
            make_model="BMW 3 Series",
            first_seen=now - timedelta(hours=4),
            last_seen=now - timedelta(hours=1),
            is_active=False
        )
        v3 = Vehicle(
            plate_number="DL08TR9999",
            vehicle_type="truck",
            color="Blue",
            make_model="Ford F-150",
            first_seen=now - timedelta(minutes=45),
            last_seen=now,
            is_active=True
        )
        db.add_all([v1, v2, v3])
        db.flush()

        print("Seeding Parking Sessions...")
        s1 = ParkingSession(
            vehicle_id=v1.id,
            zone_id="zone_a1",
            camera_id="cam_01",
            track_id=101,
            entry_time=now - timedelta(hours=2),
            exit_time=None,
            status="active",
            confidence=0.96,
            last_anchor_point=[200, 400]
        )
        s2 = ParkingSession(
            vehicle_id=v2.id,
            zone_id="zone_a2",
            camera_id="cam_01",
            track_id=102,
            entry_time=now - timedelta(hours=4),
            exit_time=now - timedelta(hours=1),
            status="completed",
            confidence=0.91,
            last_anchor_point=[450, 400]
        )
        s3 = ParkingSession(
            vehicle_id=v3.id,
            zone_id="zone_ev1",
            camera_id="cam_01",
            track_id=103,
            entry_time=now - timedelta(minutes=45),
            exit_time=None,
            status="active",
            confidence=0.98,
            last_anchor_point=[700, 400]
        )
        db.add_all([s1, s2, s3])
        db.flush()

        # Update zone occupancy
        zone_a1 = db.query(ParkingZone).filter(ParkingZone.id == "zone_a1").first()
        if zone_a1:
            zone_a1.is_occupied = True
        zone_ev1 = db.query(ParkingZone).filter(ParkingZone.id == "zone_ev1").first()
        if zone_ev1:
            zone_ev1.is_occupied = True

        db.commit()
        print("Database seeded successfully!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
