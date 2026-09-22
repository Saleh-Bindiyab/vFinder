"""
Parking Session Service — Milestone 7
=====================================
Core business logic managing vehicle parking stays, real-time tracking
event ingestion, zone occupancy synchronization, and session timeouts.
"""

from datetime import datetime, timedelta, timezone
import logging
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.event import TrackingEvent
from app.models.session import ParkingSession
from app.models.vehicle import Vehicle
from app.models.zone import ParkingZone
from app.services.vehicle_service import VehicleService
from app.services.zone_service import ParkingZoneService

logger = logging.getLogger(__name__)


class ParkingSessionService:
    """
    Coordinates parking sessions, vision tracking events, and zone occupancy.
    """

    @staticmethod
    def get_session_by_id(db: Session, session_id: str) -> Optional[ParkingSession]:
        """Fetch a parking session by ID with related vehicle, zone, and camera preloaded."""
        stmt = (
            select(ParkingSession)
            .where(ParkingSession.id == session_id)
            .options(
                joinedload(ParkingSession.vehicle),
                joinedload(ParkingSession.zone),
                joinedload(ParkingSession.camera)
            )
        )
        return db.execute(stmt).scalars().first()

    @staticmethod
    def get_active_session_by_vehicle(db: Session, vehicle_id: str) -> Optional[ParkingSession]:
        """Find currently active session for a vehicle."""
        stmt = (
            select(ParkingSession)
            .where(
                ParkingSession.vehicle_id == vehicle_id,
                ParkingSession.status == "active"
            )
            .options(
                joinedload(ParkingSession.vehicle),
                joinedload(ParkingSession.zone),
                joinedload(ParkingSession.camera)
            )
            .order_by(ParkingSession.entry_time.desc())
        )
        return db.execute(stmt).scalars().first()

    @staticmethod
    def get_active_session_by_plate(db: Session, plate_number: str) -> Optional[ParkingSession]:
        """Find currently active session by vehicle license plate."""
        vehicle = VehicleService.get_by_plate(db, plate_number)
        if not vehicle:
            return None
        return ParkingSessionService.get_active_session_by_vehicle(db, vehicle.id)

    @staticmethod
    def get_active_session_by_track(
        db: Session,
        camera_id: str,
        track_id: int
    ) -> Optional[ParkingSession]:
        """Find active session associated with a specific camera and vision track ID."""
        stmt = (
            select(ParkingSession)
            .where(
                ParkingSession.camera_id == camera_id,
                ParkingSession.track_id == track_id,
                ParkingSession.status == "active"
            )
            .options(
                joinedload(ParkingSession.vehicle),
                joinedload(ParkingSession.zone),
                joinedload(ParkingSession.camera)
            )
            .order_by(ParkingSession.entry_time.desc())
        )
        return db.execute(stmt).scalars().first()

    @staticmethod
    def create_session(
        db: Session,
        vehicle_id: str,
        camera_id: str,
        zone_id: Optional[str] = None,
        track_id: Optional[int] = None,
        last_anchor_point: Optional[List[int]] = None,
        confidence: float = 1.0,
        entry_time: Optional[datetime] = None
    ) -> ParkingSession:
        """Create a new active parking stay session."""
        now = datetime.now(timezone.utc)
        session = ParkingSession(
            vehicle_id=vehicle_id,
            camera_id=camera_id,
            zone_id=zone_id,
            track_id=track_id,
            entry_time=entry_time or now,
            status="active",
            confidence=confidence,
            last_anchor_point=last_anchor_point,
            created_at=now,
            updated_at=now
        )
        db.add(session)

        # Mark zone as occupied if assigned
        if zone_id:
            ParkingZoneService.set_occupancy(db, zone_id, is_occupied=True)

        db.commit()
        db.refresh(session)
        logger.info(f"Created parking session '{session.id}' for vehicle '{vehicle_id}' in zone '{zone_id}'")
        return session

    @staticmethod
    def update_session_position(
        db: Session,
        session_id: str,
        zone_id: Optional[str],
        anchor_point: Optional[List[int]] = None,
        confidence: float = 1.0
    ) -> Optional[ParkingSession]:
        """Update vehicle location within parking facility."""
        session = ParkingSessionService.get_session_by_id(db, session_id)
        if not session:
            return None

        now = datetime.now(timezone.utc)
        old_zone_id = session.zone_id

        if old_zone_id != zone_id:
            # Free previous zone if leaving
            if old_zone_id:
                ParkingZoneService.set_occupancy(db, old_zone_id, is_occupied=False)
            # Occupy new zone if entering
            if zone_id:
                ParkingZoneService.set_occupancy(db, zone_id, is_occupied=True)
            session.zone_id = zone_id

        if anchor_point is not None:
            session.last_anchor_point = anchor_point

        session.confidence = confidence
        session.updated_at = now
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def close_session(
        db: Session,
        session_id: str,
        exit_time: Optional[datetime] = None,
        reason: str = "completed"
    ) -> Optional[ParkingSession]:
        """Close an active parking session."""
        session = ParkingSessionService.get_session_by_id(db, session_id)
        if not session:
            return None

        now = datetime.now(timezone.utc)
        session.status = reason
        session.exit_time = exit_time or now
        session.updated_at = now

        # Free occupied zone
        if session.zone_id:
            ParkingZoneService.set_occupancy(db, session.zone_id, is_occupied=False)

        # Update vehicle active status
        if session.vehicle:
            session.vehicle.is_active = False
            session.vehicle.last_seen = session.exit_time

        db.commit()
        db.refresh(session)
        logger.info(f"Closed parking session '{session.id}' with status '{reason}'")
        return session

    @staticmethod
    def record_tracking_event(
        db: Session,
        session_id: Optional[str],
        camera_id: str,
        track_id: int,
        bbox: Dict[str, int],
        frame_index: Optional[int] = None,
        frame_timestamp: Optional[datetime] = None,
        confidence: float = 1.0,
        zone_id: Optional[str] = None
    ) -> TrackingEvent:
        """Log an atomic frame observation event."""
        now = datetime.now(timezone.utc)
        event = TrackingEvent(
            session_id=session_id,
            camera_id=camera_id,
            track_id=track_id,
            zone_id=zone_id,
            frame_index=frame_index,
            frame_timestamp=frame_timestamp or now,
            bbox=bbox,
            confidence=confidence,
            created_at=now
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return event

    @staticmethod
    def process_track_observation(
        db: Session,
        camera_id: str,
        track_id: int,
        bbox: Dict[str, int],
        zone_id: Optional[str] = None,
        anchor_point: Optional[List[int]] = None,
        plate_number: Optional[str] = None,
        vehicle_type: str = "car",
        confidence: float = 1.0,
        frame_index: Optional[int] = None,
        frame_timestamp: Optional[datetime] = None
    ) -> ParkingSession:
        """
        High-level integration bridge: processes a single vision track sighting,
        associates or creates parking session, updates zone state, and logs event.
        """
        now = frame_timestamp or datetime.now(timezone.utc)

        # 1. Look for existing active session for this track on this camera
        session = ParkingSessionService.get_active_session_by_track(db, camera_id, track_id)

        # 2. If plate number is provided, ensure vehicle entity has the plate linked
        if session and plate_number:
            if not session.vehicle.plate_number:
                session.vehicle.plate_number = plate_number.strip().upper()
                session.vehicle.last_seen = now
                db.commit()

        # 3. If no session by track, check if there's an active session by plate
        if not session and plate_number:
            session = ParkingSessionService.get_active_session_by_plate(db, plate_number)
            if session:
                session.track_id = track_id
                session.camera_id = camera_id
                db.commit()

        # 4. If still no active session, create a new vehicle and session
        if not session:
            vehicle = VehicleService.get_or_create(
                db=db,
                plate_number=plate_number,
                vehicle_type=vehicle_type
            )
            session = ParkingSessionService.create_session(
                db=db,
                vehicle_id=vehicle.id,
                camera_id=camera_id,
                zone_id=zone_id,
                track_id=track_id,
                last_anchor_point=anchor_point,
                confidence=confidence,
                entry_time=now
            )
        else:
            # Update existing active session position & zone
            ParkingSessionService.update_session_position(
                db=db,
                session_id=session.id,
                zone_id=zone_id,
                anchor_point=anchor_point,
                confidence=confidence
            )

        # 5. Log tracking event
        ParkingSessionService.record_tracking_event(
            db=db,
            session_id=session.id,
            camera_id=camera_id,
            track_id=track_id,
            bbox=bbox,
            frame_index=frame_index,
            frame_timestamp=now,
            confidence=confidence,
            zone_id=zone_id
        )

        return session

    @staticmethod
    def timeout_lost_sessions(db: Session, timeout_minutes: int = 15) -> int:
        """
        Scan for active sessions that haven't received updates for `timeout_minutes`
        and automatically mark them as 'lost' while freeing their parking zone.

        Returns:
            Number of sessions timed out.
        """
        cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=timeout_minutes)
        stmt = (
            select(ParkingSession)
            .where(
                ParkingSession.status == "active",
                ParkingSession.updated_at < cutoff_time
            )
        )
        stale_sessions = list(db.execute(stmt).scalars().all())

        count = 0
        for sess in stale_sessions:
            ParkingSessionService.close_session(
                db=db,
                session_id=sess.id,
                exit_time=sess.updated_at,
                reason="lost"
            )
            count += 1

        if count > 0:
            logger.info(f"Timed out {count} lost parking session(s) older than {timeout_minutes} minutes")
        return count

    @staticmethod
    def list_active_sessions(
        db: Session,
        camera_id: Optional[str] = None,
        zone_id: Optional[str] = None
    ) -> List[ParkingSession]:
        """List all currently active parking sessions with preloaded relations."""
        stmt = (
            select(ParkingSession)
            .where(ParkingSession.status == "active")
            .options(
                joinedload(ParkingSession.vehicle),
                joinedload(ParkingSession.zone),
                joinedload(ParkingSession.camera)
            )
        )
        if camera_id:
            stmt = stmt.where(ParkingSession.camera_id == camera_id)
        if zone_id:
            stmt = stmt.where(ParkingSession.zone_id == zone_id)

        stmt = stmt.order_by(ParkingSession.entry_time.desc())
        return list(db.execute(stmt).scalars().all())

    @staticmethod
    def list_recent_sessions(
        db: Session,
        skip: int = 0,
        limit: int = 50
    ) -> List[ParkingSession]:
        """List recent parking sessions (active and completed)."""
        stmt = (
            select(ParkingSession)
            .options(
                joinedload(ParkingSession.vehicle),
                joinedload(ParkingSession.zone),
                joinedload(ParkingSession.camera)
            )
            .order_by(ParkingSession.entry_time.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.execute(stmt).scalars().all())
