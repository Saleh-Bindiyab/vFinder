"""
vFinder — Health Check Endpoint
================================
GET /api/health

Returns a simple status object confirming the API is running.
Used by load balancers, Docker healthchecks, and monitoring tools.
"""

import logging

from fastapi import APIRouter

from app.schemas.health import HealthResponse

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="API Health Check",
    description="Returns the current health status of the vFinder API service.",
)
async def health_check() -> HealthResponse:
    """
    Return a simple health-check response.

    This endpoint must always respond with HTTP 200 when the service is
    running. Downstream checks (database connectivity, model readiness)
    will be added in later milestones via a separate /api/health/detailed
    endpoint.
    """
    logger.debug("Health check called")
    return HealthResponse(status="ok", service="vFinder API")
