"""
vFinder — WebSocket Connection Manager
======================================
Provides a thread-safe singleton ConnectionManager to keep track of active
client WebSocket connections and broadcast tracking events.
"""

import logging
from typing import List
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages active client WebSocket connections and coordinates broadcasts.
    """

    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept connection and add to registry."""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total active connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """Remove connection from registry."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Total active connections: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Send a JSON payload to all active connections."""
        if not self.active_connections:
            return

        logger.debug(f"Broadcasting message to {len(self.active_connections)} client(s)")
        disconnected_sockets = []

        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to client: {e}")
                # Schedule for removal if broken connection
                disconnected_sockets.append(connection)

        # Cleanup any stale connections found during broadcast
        for conn in disconnected_sockets:
            self.disconnect(conn)


# Global singleton instance
manager = ConnectionManager()
