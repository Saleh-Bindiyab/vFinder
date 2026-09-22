"""
Vehicles API Endpoints — Milestone 9
====================================
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.session import SessionDetailResponse
from app.schemas.vehicle import VehicleLookupResponse, VehicleResponse
from app.services.session_service import ParkingSessionService
from app.services.vehicle_service import VehicleService

router = APIRouter()


@router.get("", response_model=List[VehicleResponse])
def list_vehicles(
    is_active: Optional[bool] = None,
    q: Optional[str] = Query(None, description="Search by partial plate number"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """List vehicles with optional filters."""
    if q:
        # Search by plate substring overrides active filter in this simple implementation
        vehicles = VehicleService.search_by_plate(db, query=q, limit=limit)
    else:
        vehicles = VehicleService.list_vehicles(db, is_active=is_active, skip=skip, limit=limit)
    return vehicles


@router.get("/{plate}", response_model=VehicleLookupResponse)
def lookup_vehicle(plate: str, db: Session = Depends(get_db)):
    """
    Look up a vehicle by exact license plate.
    Includes active session and location details if currently parked.
    """
    vehicle = VehicleService.get_by_plate(db, plate)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    response_data = vehicle.__dict__.copy()

    # Find active session to populate location
    active_session = ParkingSessionService.get_active_session_by_vehicle(db, vehicle.id)
    if active_session:
        response_data["active_session_id"] = active_session.id
        response_data["current_zone_id"] = active_session.zone_id
        response_data["current_camera_id"] = active_session.camera_id
        response_data["last_anchor_point"] = active_session.last_anchor_point

    return VehicleLookupResponse(**response_data)


@router.get("/{vehicle_id}/history", response_model=List[SessionDetailResponse])
def get_vehicle_history(
    vehicle_id: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get the parking session history for a specific vehicle."""
    vehicle = VehicleService.get_by_id(db, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    # The easiest way is to filter sessions by vehicle_id
    # We can fetch them via session service, but we don't have a specific method for it yet.
    # Let's import the session model and do a direct query for now, or add a method.
    # We'll do a direct query for simplicity and speed.
    from sqlalchemy import select
    from sqlalchemy.orm import joinedload
    from app.models.session import ParkingSession

    stmt = (
        select(ParkingSession)
        .where(ParkingSession.vehicle_id == vehicle_id)
        .options(
            joinedload(ParkingSession.vehicle),
            joinedload(ParkingSession.zone),
            joinedload(ParkingSession.camera)
        )
        .order_by(ParkingSession.entry_time.desc())
        .offset(skip)
        .limit(limit)
    )
    sessions = list(db.execute(stmt).scalars().all())
    return sessions
