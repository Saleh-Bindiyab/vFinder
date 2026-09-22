"""
vFinder Schemas Package — Milestone 7
=====================================
Pydantic models for API validation and serialization.
"""

from app.schemas.camera import CameraBase, CameraCreate, CameraResponse, CameraUpdate
from app.schemas.health import HealthResponse
from app.schemas.session import (
    SessionBase,
    SessionCreate,
    SessionDetailResponse,
    SessionResponse,
    SessionUpdate,
    TrackingEventResponse,
    TrackObservationRequest,
)
from app.schemas.stats import SystemStatsResponse
from app.schemas.vehicle import VehicleBase, VehicleCreate, VehicleLookupResponse, VehicleResponse, VehicleUpdate
from app.schemas.zone import (
    ZoneBase,
    ZoneCreate,
    ZoneOccupancyResponse,
    ZoneResponse,
    ZoneUpdate,
)

__all__ = [
    "HealthResponse",
    "CameraBase",
    "CameraCreate",
    "CameraUpdate",
    "CameraResponse",
    "ZoneBase",
    "ZoneCreate",
    "ZoneUpdate",
    "ZoneResponse",
    "ZoneOccupancyResponse",
    "VehicleBase",
    "VehicleCreate",
    "VehicleUpdate",
    "VehicleResponse",
    "VehicleLookupResponse",
    "SessionBase",
    "SessionCreate",
    "SessionUpdate",
    "SessionResponse",
    "SessionDetailResponse",
    "TrackingEventResponse",
    "TrackObservationRequest",
    "SystemStatsResponse",
]
