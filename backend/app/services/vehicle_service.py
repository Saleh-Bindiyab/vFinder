"""
Vehicle Service — Milestone 7
==============================
Business logic for managing vehicle entities, license plate lookups,
and vehicle status tracking.
"""

from datetime import datetime, timezone
import logging
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.vehicle import Vehicle

logger = logging.getLogger(__name__)


class VehicleService:
    """
    Service layer for vehicle operations.
    """

    @staticmethod
    def get_by_id(db: Session, vehicle_id: str) -> Optional[Vehicle]:
        """Fetch a vehicle by UUID."""
        return db.get(Vehicle, vehicle_id)

    @staticmethod
    def get_by_plate(db: Session, plate_number: str) -> Optional[Vehicle]:
        """Fetch a vehicle by exact license plate (case-insensitive)."""
        clean_plate = plate_number.strip().upper()
        stmt = select(Vehicle).where(Vehicle.plate_number == clean_plate)
        return db.execute(stmt).scalars().first()

    @staticmethod
    def search_by_plate(db: Session, query: str, limit: int = 10) -> List[Vehicle]:
        """Search vehicles by partial license plate string."""
        clean_query = query.strip().upper()
        stmt = (
            select(Vehicle)
            .where(Vehicle.plate_number.ilike(f"%{clean_query}%"))
            .order_by(Vehicle.last_seen.desc())
            .limit(limit)
        )
        return list(db.execute(stmt).scalars().all())

    @staticmethod
    def get_or_create(
        db: Session,
        plate_number: Optional[str] = None,
        vehicle_type: str = "car",
        color: Optional[str] = None,
        make_model: Optional[str] = None
    ) -> Vehicle:
        """
        Retrieve an existing vehicle by plate number or create a new vehicle.
        """
        now = datetime.now(timezone.utc)

        if plate_number:
            clean_plate = plate_number.strip().upper()
            existing = VehicleService.get_by_plate(db, clean_plate)
            if existing:
                existing.last_seen = now
                existing.is_active = True
                if color and not existing.color:
                    existing.color = color
                if make_model and not existing.make_model:
                    existing.make_model = make_model
                db.commit()
                db.refresh(existing)
                return existing

            # Create with plate
            vehicle = Vehicle(
                plate_number=clean_plate,
                vehicle_type=vehicle_type,
                color=color,
                make_model=make_model,
                first_seen=now,
                last_seen=now,
                is_active=True
            )
        else:
            # Create anonymous/temporary vehicle (e.g. tracked before OCR plate read)
            vehicle = Vehicle(
                plate_number=None,
                vehicle_type=vehicle_type,
                color=color,
                make_model=make_model,
                first_seen=now,
                last_seen=now,
                is_active=True
            )

        db.add(vehicle)
        db.commit()
        db.refresh(vehicle)
        logger.info(f"Created vehicle (id: {vehicle.id}, plate: {vehicle.plate_number}, type: {vehicle.vehicle_type})")
        return vehicle

    @staticmethod
    def update_vehicle(
        db: Session,
        vehicle_id: str,
        plate_number: Optional[str] = None,
        vehicle_type: Optional[str] = None,
        color: Optional[str] = None,
        make_model: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> Optional[Vehicle]:
        """Update vehicle details."""
        vehicle = VehicleService.get_by_id(db, vehicle_id)
        if not vehicle:
            return None

        if plate_number is not None:
            vehicle.plate_number = plate_number.strip().upper()
        if vehicle_type is not None:
            vehicle.vehicle_type = vehicle_type
        if color is not None:
            vehicle.color = color
        if make_model is not None:
            vehicle.make_model = make_model
        if is_active is not None:
            vehicle.is_active = is_active

        vehicle.last_seen = datetime.now(timezone.utc)
        db.commit()
        db.refresh(vehicle)
        return vehicle

    @staticmethod
    def list_vehicles(
        db: Session,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[Vehicle]:
        """List vehicles with optional active status filter."""
        stmt = select(Vehicle)
        if is_active is not None:
            stmt = stmt.where(Vehicle.is_active == is_active)
        stmt = stmt.order_by(Vehicle.last_seen.desc()).offset(skip).limit(limit)
        return list(db.execute(stmt).scalars().all())
