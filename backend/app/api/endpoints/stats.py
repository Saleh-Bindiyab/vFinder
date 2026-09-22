"""
Stats API Endpoint — Milestone 9
==================================
System-wide aggregated statistics endpoint.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.camera import Camera
from app.models.session import ParkingSession
from app.models.vehicle import Vehicle
from app.models.zone import ParkingZone
from app.schemas.stats import SystemStatsResponse

router = APIRouter()


@router.get("", response_model=SystemStatsResponse)
def get_system_stats(db: Session = Depends(get_db)):
    """Return overall system health and statistics."""
    total_vehicles = db.execute(select(func.count(Vehicle.id))).scalar() or 0
    active_sessions = (
        db.execute(
            select(func.count(ParkingSession.id)).where(ParkingSession.status == "active")
        ).scalar()
        or 0
    )
    total_zones = db.execute(select(func.count(ParkingZone.id))).scalar() or 0
    occupied_zones = (
        db.execute(
            select(func.count(ParkingZone.id)).where(ParkingZone.is_occupied == True)
        ).scalar()
        or 0
    )
    free_zones = total_zones - occupied_zones
    occupancy_rate_pct = round((occupied_zones / total_zones * 100.0) if total_zones > 0 else 0.0, 1)
    active_cameras = (
        db.execute(
            select(func.count(Camera.id)).where(Camera.is_active == True)
        ).scalar()
        or 0
    )

    return SystemStatsResponse(
        total_vehicles=total_vehicles,
        active_sessions=active_sessions,
        total_zones=total_zones,
        occupied_zones=occupied_zones,
        free_zones=free_zones,
        occupancy_rate_pct=occupancy_rate_pct,
        active_cameras=active_cameras,
    )
