"""
vFinder — Health Response Schema
==================================
Pydantic models for the /api/health response.
"""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Response schema for GET /api/health."""

    status: str
    service: str

    model_config = {"json_schema_extra": {"example": {"status": "ok", "service": "vFinder API"}}}
