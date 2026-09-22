"""
vFinder — Main API Router
==========================
All API routes are registered here and mounted under the /api prefix
in main.py. Add new endpoint modules here as milestones progress.
"""

from fastapi import APIRouter

from app.api.endpoints import cameras, health, sessions, stats, vehicles, vision, zones

api_router = APIRouter()

# ── Health ────────────────────────────────────────────────────────────────────
api_router.include_router(health.router, tags=["health"])

# ── Vehicles ──────────────────────────────────────────────────────────────────
api_router.include_router(vehicles.router, prefix="/vehicles", tags=["vehicles"])

# ── Parking Zones ─────────────────────────────────────────────────────────────
api_router.include_router(zones.router, prefix="/zones", tags=["zones"])

# ── Cameras ───────────────────────────────────────────────────────────────────
api_router.include_router(cameras.router, prefix="/cameras", tags=["cameras"])

# ── Sessions ──────────────────────────────────────────────────────────────────
api_router.include_router(sessions.router, prefix="/sessions", tags=["sessions"])

# ── Stats ─────────────────────────────────────────────────────────────────────
api_router.include_router(stats.router, prefix="/stats", tags=["stats"])

# ── Vision ────────────────────────────────────────────────────────────────────
api_router.include_router(vision.router, prefix="/vision", tags=["vision"])

