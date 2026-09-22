"""
Zones API Endpoints — Milestone 9
==================================
CRUD endpoints for parking zones and occupancy analytics.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.zone import ZoneCreate, ZoneOccupancyResponse, ZoneResponse, ZoneUpdate
from app.services.session_service import ParkingSessionService
from app.services.zone_service import ParkingZoneService

router = APIRouter()


@router.get("", response_model=List[ZoneResponse])
def list_zones(
    camera_id: Optional[str] = None,
    zone_type: Optional[str] = None,
    is_occupied: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    """List parking zones with optional filters."""
    return ParkingZoneService.list_zones(
        db, camera_id=camera_id, zone_type=zone_type, is_occupied=is_occupied
    )


@router.get("/stats/occupancy")
def get_occupancy_stats(
    camera_id: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Get real-time zone occupancy statistics."""
    return ParkingZoneService.get_occupancy_stats(db, camera_id=camera_id)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(zone_id: str, db: Session = Depends(get_db)):
    """Get details for a specific parking zone."""
    zone = ParkingZoneService.get_by_id(db, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Parking zone not found")
    return zone


@router.post("", response_model=ZoneResponse, status_code=201)
def create_zone(payload: ZoneCreate, db: Session = Depends(get_db)):
    """Create a new parking zone."""
    existing = ParkingZoneService.get_by_id(db, payload.id)
    if existing:
        raise HTTPException(status_code=409, detail=f"Zone '{payload.id}' already exists")
    zone = ParkingZoneService.create_or_update_zone(
        db=db,
        zone_id=payload.id,
        name=payload.name,
        camera_id=payload.camera_id,
        polygon_coords=payload.polygon_coords,
        capacity=payload.capacity,
        zone_type=payload.zone_type,
        floor_number=payload.floor_number,
        section=payload.section,
        extra_metadata=payload.extra_metadata,
    )
    return zone


@router.put("/{zone_id}", response_model=ZoneResponse)
def update_zone(zone_id: str, payload: ZoneUpdate, db: Session = Depends(get_db)):
    """Update an existing parking zone."""
    zone = ParkingZoneService.get_by_id(db, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Parking zone not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(zone, field, value)

    from datetime import datetime, timezone
    zone.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(zone)
    return zone


@router.delete("/{zone_id}", status_code=204)
def delete_zone(zone_id: str, db: Session = Depends(get_db)):
    """Delete a parking zone."""
    zone = ParkingZoneService.get_by_id(db, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Parking zone not found")
    db.delete(zone)
    db.commit()
