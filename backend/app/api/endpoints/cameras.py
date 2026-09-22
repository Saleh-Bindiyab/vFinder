"""
Cameras API Endpoints — Milestone 9
=====================================
CRUD endpoints for managing camera registrations.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.camera import CameraCreate, CameraResponse, CameraUpdate
from app.services.camera_service import CameraService

router = APIRouter()


@router.get("", response_model=List[CameraResponse])
def list_cameras(
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """List registered cameras."""
    return CameraService.list_cameras(db, is_active=is_active, skip=skip, limit=limit)


@router.get("/{camera_id}", response_model=CameraResponse)
def get_camera(camera_id: str, db: Session = Depends(get_db)):
    """Get a camera by ID."""
    camera = CameraService.get_by_id(db, camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    return camera


@router.post("", response_model=CameraResponse, status_code=201)
def create_camera(payload: CameraCreate, db: Session = Depends(get_db)):
    """Register a new camera."""
    existing = CameraService.get_by_id(db, payload.id)
    if existing:
        raise HTTPException(status_code=409, detail=f"Camera '{payload.id}' already exists")
    return CameraService.create_camera(
        db=db,
        id=payload.id,
        name=payload.name,
        location=payload.location,
        stream_url=payload.stream_url,
        fps=payload.fps,
        resolution=payload.resolution,
        is_active=payload.is_active,
    )


@router.put("/{camera_id}", response_model=CameraResponse)
def update_camera(camera_id: str, payload: CameraUpdate, db: Session = Depends(get_db)):
    """Update camera configuration."""
    camera = CameraService.update_camera(
        db=db,
        camera_id=camera_id,
        **payload.model_dump(exclude_unset=True),
    )
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    return camera


@router.delete("/{camera_id}", status_code=204)
def delete_camera(camera_id: str, db: Session = Depends(get_db)):
    """Delete a camera (cascades to zones and events)."""
    deleted = CameraService.delete_camera(db, camera_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Camera not found")
