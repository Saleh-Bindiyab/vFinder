"""
Parking Zone Service — Milestone 7
==================================
Business logic for parking zone management and real-time occupancy status.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.zone import ParkingZone

logger = logging.getLogger(__name__)


class ParkingZoneService:
    """
    Service layer for parking zone operations.
    """

    @staticmethod
    def get_by_id(db: Session, zone_id: str) -> Optional[ParkingZone]:
        """Fetch a parking zone by its unique ID."""
        return db.get(ParkingZone, zone_id)

    @staticmethod
    def list_zones(
        db: Session,
        camera_id: Optional[str] = None,
        zone_type: Optional[str] = None,
        is_occupied: Optional[bool] = None
    ) -> List[ParkingZone]:
        """List parking zones with optional filters."""
        stmt = select(ParkingZone)
        if camera_id is not None:
            stmt = stmt.where(ParkingZone.camera_id == camera_id)
        if zone_type is not None:
            stmt = stmt.where(ParkingZone.zone_type == zone_type)
        if is_occupied is not None:
            stmt = stmt.where(ParkingZone.is_occupied == is_occupied)

        stmt = stmt.order_by(ParkingZone.name.asc())
        return list(db.execute(stmt).scalars().all())

    @staticmethod
    def set_occupancy(db: Session, zone_id: str, is_occupied: bool) -> Optional[ParkingZone]:
        """Update the occupancy state of a parking zone."""
        zone = ParkingZoneService.get_by_id(db, zone_id)
        if not zone:
            return None

        if zone.is_occupied != is_occupied:
            zone.is_occupied = is_occupied
            zone.updated_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(zone)
            logger.info(f"Updated zone '{zone_id}' occupancy -> {'OCCUPIED' if is_occupied else 'FREE'}")

        return zone

    @staticmethod
    def create_or_update_zone(
        db: Session,
        zone_id: str,
        name: str,
        camera_id: str,
        polygon_coords: List[List[float]],
        capacity: int = 1,
        zone_type: str = "standard",
        floor_number: int = 1,
        section: Optional[str] = "A",
        extra_metadata: Optional[Dict[str, Any]] = None
    ) -> ParkingZone:
        """Create or update a parking zone."""
        zone = ParkingZoneService.get_by_id(db, zone_id)
        now = datetime.now(timezone.utc)

        if zone:
            zone.name = name
            zone.camera_id = camera_id
            zone.polygon_coords = polygon_coords
            zone.capacity = capacity
            zone.zone_type = zone_type
            zone.floor_number = floor_number
            zone.section = section
            if extra_metadata is not None:
                zone.extra_metadata = extra_metadata
            zone.updated_at = now
        else:
            zone = ParkingZone(
                id=zone_id,
                name=name,
                camera_id=camera_id,
                polygon_coords=polygon_coords,
                capacity=capacity,
                zone_type=zone_type,
                floor_number=floor_number,
                section=section,
                is_occupied=False,
                extra_metadata=extra_metadata or {},
                created_at=now,
                updated_at=now
            )
            db.add(zone)

        db.commit()
        db.refresh(zone)
        return zone

    @staticmethod
    def get_occupancy_stats(db: Session, camera_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Calculate total, occupied, and available slots.
        """
        from sqlalchemy import Integer, cast

        stmt = select(
            func.count(ParkingZone.id).label("total"),
            func.sum(cast(ParkingZone.is_occupied, Integer)).label("occupied")
        )
        if camera_id:
            stmt = stmt.where(ParkingZone.camera_id == camera_id)

        res = db.execute(stmt).first()
        total = res.total if res and res.total else 0
        occupied = res.occupied if res and res.occupied else 0
        free = total - occupied
        rate = (occupied / total * 100.0) if total > 0 else 0.0

        return {
            "total_slots": total,
            "occupied_slots": occupied,
            "free_slots": free,
            "occupancy_rate_pct": round(rate, 1)
        }
