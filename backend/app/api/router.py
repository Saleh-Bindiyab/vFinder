"""
vFinder — Main API Router
==========================
All API routes are registered here and mounted under the /api prefix
in main.py. Add new endpoint modules here as milestones progress.
"""

from fastapi import APIRouter

from app.api.endpoints import health

api_router = APIRouter()

# ── Health ────────────────────────────────────────────────────────────────────
api_router.include_router(
    health.router,
    tags=["health"],
)

# Future milestones — uncomment as implemented:
# from app.api.endpoints import vehicles, zones, cameras, sessions
# api_router.include_router(vehicles.router, prefix="/vehicles", tags=["vehicles"])
# api_router.include_router(zones.router,    prefix="/zones",    tags=["zones"])
# api_router.include_router(cameras.router,  prefix="/cameras",  tags=["cameras"])
# api_router.include_router(sessions.router, prefix="/sessions", tags=["sessions"])
