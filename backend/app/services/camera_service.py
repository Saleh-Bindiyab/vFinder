"""
Camera Service — Milestone 9
==============================
Business logic for managing camera entities.
"""

from datetime import datetime, timezone
import logging
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.camera import Camera

logger = logging.getLogger(__name__)


class CameraService:
    """
    Service layer for camera operations.
    """

    @staticmethod
    def get_by_id(db: Session, camera_id: str) -> Optional[Camera]:
        """Fetch a camera by its ID."""
        return db.get(Camera, camera_id)

    @staticmethod
    def list_cameras(
        db: Session,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[Camera]:
        """List cameras with optional active status filter."""
        stmt = select(Camera)
        if is_active is not None:
            stmt = stmt.where(Camera.is_active == is_active)
        stmt = stmt.order_by(Camera.name.asc()).offset(skip).limit(limit)
        return list(db.execute(stmt).scalars().all())

    @staticmethod
    def create_camera(
        db: Session,
        id: str,
        name: str,
        location: str,
        stream_url: str,
        fps: float = 30.0,
        resolution: Optional[str] = "1280x720",
        is_active: bool = True
    ) -> Camera:
        """Create a new camera."""
        now = datetime.now(timezone.utc)
        camera = Camera(
            id=id,
            name=name,
            location=location,
            stream_url=stream_url,
            fps=fps,
            resolution=resolution,
            is_active=is_active,
            created_at=now,
            updated_at=now
        )
        db.add(camera)
        db.commit()
        db.refresh(camera)
        logger.info(f"Created camera (id: {camera.id}, name: {camera.name})")
        return camera

    @staticmethod
    def update_camera(
        db: Session,
        camera_id: str,
        name: Optional[str] = None,
        location: Optional[str] = None,
        stream_url: Optional[str] = None,
        fps: Optional[float] = None,
        resolution: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> Optional[Camera]:
        """Update an existing camera."""
        camera = CameraService.get_by_id(db, camera_id)
        if not camera:
            return None

        if name is not None:
            camera.name = name
        if location is not None:
            camera.location = location
        if stream_url is not None:
            camera.stream_url = stream_url
        if fps is not None:
            camera.fps = fps
        if resolution is not None:
            camera.resolution = resolution
        if is_active is not None:
            camera.is_active = is_active

        camera.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(camera)
        return camera

    @staticmethod
    def delete_camera(db: Session, camera_id: str) -> bool:
        """Delete a camera by ID."""
        camera = CameraService.get_by_id(db, camera_id)
        if not camera:
            return False

        db.delete(camera)
        db.commit()
        logger.info(f"Deleted camera (id: {camera_id})")
        return True
