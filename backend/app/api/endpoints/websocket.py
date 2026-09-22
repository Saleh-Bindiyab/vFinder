"""
vFinder — WebSocket Endpoint
============================
Exposes a WebSocket connection endpoint for real-time monitoring.
"""

import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.websocket import manager

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws/monitor")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time event streaming.
    Clients connect to listen to live vehicle tracking updates.
    """
    await manager.connect(websocket)
    try:
        # Keep connection open. We don't expect messages back from client in this monitor-only setup,
        # but we must listen to receive disconnection events.
        while True:
            # Wait for any data from client (discard/ignore)
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket connection error on track {websocket}: {e}")
        manager.disconnect(websocket)
