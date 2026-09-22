"""
Sessions API Endpoints — Milestone 9
======================================
Endpoints for parking session management and vision pipeline ingestion.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.session import (
    ActivePinResponse,
    SessionCreate,
    SessionDetailResponse,
    SessionResponse,
    TrackObservationRequest,
)
from app.services.session_service import ParkingSessionService

router = APIRouter()


@router.get("/active-pins", response_model=List[ActivePinResponse])
def get_active_pins(
    camera_id: Optional[str] = Query(None, description="Filter active pins by camera ID"),
    db: Session = Depends(get_db),
):
    """Retrieve active vehicle anchor point pins for map display."""
    active_sessions = ParkingSessionService.list_active_sessions(db, camera_id=camera_id)
    pins = []
    for s in active_sessions:
        plate = s.vehicle.plate_number if s.vehicle else None
        vtype = s.vehicle.vehicle_type if s.vehicle else "car"
        pins.append({
            "session_id": s.id,
            "vehicle_id": s.vehicle_id,
            "plate_number": plate,
            "vehicle_type": vtype,
            "camera_id": s.camera_id,
            "zone_id": s.zone_id,
            "anchor_point": s.last_anchor_point,
        })
    return pins



@router.get("", response_model=List[SessionDetailResponse])
def list_sessions(
    status: Optional[str] = Query(None, description="Filter by status: active, completed, lost"),
    camera_id: Optional[str] = None,
    zone_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """List parking sessions with optional filters."""
    if status == "active" or (status is None and camera_id is None and zone_id is None):
        # Use the preloaded active sessions method when possible
        if status == "active":
            return ParkingSessionService.list_active_sessions(
                db, camera_id=camera_id, zone_id=zone_id
            )
    # Fall back to recent sessions list (all statuses)
    sessions = ParkingSessionService.list_recent_sessions(db, skip=skip, limit=limit)
    # Apply additional filters client-side (small datasets, no extra SQL complexity)
    if status:
        sessions = [s for s in sessions if s.status == status]
    if camera_id:
        sessions = [s for s in sessions if s.camera_id == camera_id]
    if zone_id:
        sessions = [s for s in sessions if s.zone_id == zone_id]
    return sessions


@router.get("/{session_id}", response_model=SessionDetailResponse)
def get_session(session_id: str, db: Session = Depends(get_db)):
    """Get detailed information about a parking session."""
    session = ParkingSessionService.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.post("", response_model=SessionResponse, status_code=201)
def create_session(payload: SessionCreate, db: Session = Depends(get_db)):
    """Manually create a parking session."""
    return ParkingSessionService.create_session(
        db=db,
        vehicle_id=payload.vehicle_id,
        camera_id=payload.camera_id,
        zone_id=payload.zone_id,
        track_id=payload.track_id,
        last_anchor_point=payload.last_anchor_point,
        confidence=payload.confidence,
        entry_time=payload.entry_time,
    )


@router.post("/{session_id}/close", response_model=SessionResponse)
def close_session(session_id: str, db: Session = Depends(get_db)):
    """Close an active parking session (mark as completed)."""
    session = ParkingSessionService.close_session(db, session_id, reason="completed")
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.post("/timeout", response_model=dict)
def timeout_lost_sessions(
    timeout_minutes: int = Query(15, description="Inactivity threshold in minutes"),
    db: Session = Depends(get_db),
):
    """Trigger cleanup of sessions that have not received updates within the timeout window."""
    count = ParkingSessionService.timeout_lost_sessions(db, timeout_minutes=timeout_minutes)
    return {"timed_out": count, "timeout_minutes": timeout_minutes}


@router.post("/observation", response_model=SessionResponse, status_code=201)
async def ingest_track_observation(
    payload: TrackObservationRequest,
    db: Session = Depends(get_db),
):
    """
    Ingest a single real-time track observation from the vision pipeline.

    This endpoint bridges the computer vision layer (YOLO + ByteTrack + Zone Mapping + ANPR)
    with the parking session service, automatically creating or updating sessions.
    """
    session = ParkingSessionService.process_track_observation(
        db=db,
        camera_id=payload.camera_id,
        track_id=payload.track_id,
        bbox=payload.bbox,
        zone_id=payload.zone_id,
        anchor_point=payload.anchor_point,
        plate_number=payload.plate_number,
        vehicle_type=payload.vehicle_type,
        confidence=payload.confidence,
        frame_index=payload.frame_index,
        frame_timestamp=payload.frame_timestamp,
    )

    # Broadcast tracking event to WebSocket clients
    from app.core.websocket import manager
    
    timestamp = payload.frame_timestamp or session.updated_at
    timestamp_str = timestamp.isoformat() if hasattr(timestamp, "isoformat") else str(timestamp)
    
    event_payload = {
        "event_type": "track_observation",
        "id": session.id,
        "camera_id": payload.camera_id,
        "track_id": payload.track_id,
        "bbox": payload.bbox,
        "zone_id": payload.zone_id,
        "anchor_point": payload.anchor_point,
        "plate_number": payload.plate_number or (session.vehicle.plate_number if session.vehicle else None),
        "vehicle_type": payload.vehicle_type,
        "confidence": payload.confidence,
        "frame_index": payload.frame_index,
        "frame_timestamp": timestamp_str,
    }
    await manager.broadcast(event_payload)

    return session
