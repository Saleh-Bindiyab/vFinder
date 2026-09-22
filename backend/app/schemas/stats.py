"""
System Stats Pydantic Schemas — Milestone 9
===========================================
Response schemas for system statistics.
"""

from pydantic import BaseModel, ConfigDict


class SystemStatsResponse(BaseModel):
    total_vehicles: int
    active_sessions: int
    total_zones: int
    occupied_zones: int
    free_zones: int
    occupancy_rate_pct: float
    active_cameras: int

    model_config = ConfigDict(from_attributes=True)
