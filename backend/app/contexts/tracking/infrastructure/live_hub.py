import asyncio
import logging
from collections import defaultdict
from uuid import UUID

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class LiveTripHub:
    """Difunde por WebSocket la ubicación y el estado de cada viaje.

    Funciona dentro de un solo proceso. Para varias réplicas de la API se debe
    reemplazar por Redis Pub/Sub o MQTT manteniendo la misma interfaz.
    """

    def __init__(self) -> None:
        self._subscribers: dict[UUID, set[WebSocket]] = defaultdict(set)
        self._loop: asyncio.AbstractEventLoop | None = None

    def bind_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        self._loop = loop

    async def connect(self, trip_id: UUID, websocket: WebSocket) -> None:
        await websocket.accept()
        self._subscribers[trip_id].add(websocket)

    def disconnect(self, trip_id: UUID, websocket: WebSocket) -> None:
        sockets = self._subscribers.get(trip_id)
        if sockets is None:
            return
        sockets.discard(websocket)
        if not sockets:
            self._subscribers.pop(trip_id, None)

    def subscriber_count(self, trip_id: UUID) -> int:
        return len(self._subscribers.get(trip_id, ()))

    async def publish(self, trip_id: UUID, message: dict) -> None:
        for websocket in list(self._subscribers.get(trip_id, ())):
            try:
                await websocket.send_json(message)
            except Exception:
                self.disconnect(trip_id, websocket)

    def publish_threadsafe(self, trip_id: UUID, message: dict) -> None:
        """Permite publicar desde código síncrono (endpoints y manejadores de eventos)."""
        if self._loop is None or self._loop.is_closed() or not self._subscribers.get(trip_id):
            return
        try:
            running = asyncio.get_running_loop()
        except RuntimeError:
            running = None
        if running is self._loop:
            self._loop.create_task(self.publish(trip_id, message))
        else:
            asyncio.run_coroutine_threadsafe(self.publish(trip_id, message), self._loop)
