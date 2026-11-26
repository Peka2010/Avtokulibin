# SSE Manager — Server-Sent Events Lifecycle

"""
SSE (Server-Sent Events) manager for diagnosis streaming.
Handles connection lifecycle, heartbeat, and message routing.
CF-06: SSE streaming protocol specification.

FIX: M-07 — Client ID now uses uuid4 instead of id(self) (memory address).
FIX: M-08 — Heartbeat loop now cleans dead clients and calls cleanup_expired.
"""

import asyncio
import json
import logging
import time
import uuid
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class SSEClient:
    """Represents a single SSE client connection."""

    def __init__(self, client_id: str, queue_size: int = 100):
        self.client_id = client_id
        self.queue: asyncio.Queue = asyncio.Queue(maxsize=queue_size)
        self.created_at = time.time()
        self.is_alive = True

    def send(self, event_type: str, data: dict) -> bool:
        """Send an SSE event to the client."""
        try:
            self.queue.put_nowait({
                "type": event_type,
                "data": data,
                "timestamp": time.time(),
            })
            return True
        except asyncio.QueueFull:
            logger.warning(f"SSE queue full for client {self.client_id}")
            return False

    def send_heartbeat(self) -> bool:
        """Send SSE heartbeat to keep connection alive."""
        return self.send("heartbeat", {"status": "alive"})

    @property
    def age(self) -> float:
        """Connection age in seconds."""
        return time.time() - self.created_at


class SSEManager:
    """Manages SSE client connections and message routing."""

    def __init__(self, max_clients: int = 100, heartbeat_interval: int = 15):
        self._clients: Dict[str, SSEClient] = {}
        self._max_clients = max_clients
        self._heartbeat_interval = heartbeat_interval
        self._heartbeat_task: Optional[asyncio.Task] = None

    async def start(self) -> None:
        """Start the SSE manager and heartbeat task."""
        self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())
        logger.info("SSE manager started")

    async def stop(self) -> None:
        """Stop the SSE manager and close all connections."""
        if self._heartbeat_task:
            self._heartbeat_task.cancel()
            try:
                await self._heartbeat_task
            except asyncio.CancelledError:
                pass

        for client_id, client in list(self._clients.items()):
            client.is_alive = False
        self._clients.clear()
        logger.info("SSE manager stopped")

    async def create_client(self, diagnosis_id: str) -> Optional[SSEClient]:
        """Create a new SSE client connection."""
        if len(self._clients) >= self._max_clients:
            logger.warning(f"Max SSE clients reached ({self._max_clients})")
            return None

        # FIX: M-07 — Use uuid4 instead of id(self) for traceable, deterministic IDs
        client_id = f"{diagnosis_id}_{uuid.uuid4().hex[:8]}"
        client = SSEClient(client_id)
        self._clients[client_id] = client

        logger.info(f"SSE client created: {client_id} (total: {len(self._clients)})")
        return client

    def get_client(self, client_id: str) -> Optional[SSEClient]:
        """Get an existing SSE client."""
        return self._clients.get(client_id)

    def remove_client(self, client_id: str) -> None:
        """Remove an SSE client connection."""
        if client_id in self._clients:
            self._clients[client_id].is_alive = False
            del self._clients[client_id]
            logger.info(f"SSE client removed: {client_id}")

    async def send_to_client(self, client_id: str, event_type: str, data: dict) -> bool:
        """Send an event to a specific client."""
        client = self.get_client(client_id)
        if not client:
            return False
        return client.send(event_type, data)

    async def _heartbeat_loop(self) -> None:
        """Send heartbeats to all connected clients.

        FIX: M-08 — Added dead client cleanup on every heartbeat cycle.
        Previously, dead clients were never removed from the loop.
        """
        while True:
            await asyncio.sleep(self._heartbeat_interval)
            dead_clients = []
            for client_id, client in list(self._clients.items()):
                if not client.send_heartbeat():
                    logger.warning(f"Heartbeat failed for client {client_id}")
                    dead_clients.append(client_id)

            # FIX: M-08 — Remove dead clients immediately
            for client_id in dead_clients:
                self.remove_client(client_id)

            # Periodic cleanup of expired connections (every 12 heartbeats = ~3min)
            if self._heartbeat_task and self._heartbeat_task.get_name():
                pass  # Always run cleanup for safety
            self.cleanup_expired(max_age=600)  # 10 min max age

    def cleanup_expired(self, max_age: float = 300) -> int:
        """Remove expired client connections."""
        expired = [
            cid for cid, c in self._clients.items()
            if c.age > max_age and not c.is_alive
        ]
        for cid in expired:
            self.remove_client(cid)
        return len(expired)
