"""Implementaciones del puerto ``PushGateway``.

El envío a Expo es una llamada HTTP que puede tardar. Para que la respuesta de la API no
espere a Expo (por ejemplo, al iniciar un viaje con 40 estudiantes), los mensajes se
entregan en un hilo aparte.
"""

import logging
from collections.abc import Callable
from concurrent.futures import Executor, ThreadPoolExecutor
from typing import Protocol

from app.contexts.notifications.application.ports import PushMessage

logger = logging.getLogger(__name__)

# Hilos dedicados a enviar push. Con uno basta: Expo acepta 100 mensajes por petición.
PUSH_WORKER_THREADS = 1


class PushSender(Protocol):
    """Lo que el despachador necesita del cliente de Expo (permite simularlo en pruebas)."""

    def send(self, messages: list[PushMessage]) -> list[str]: ...

    def receipts(self, ticket_ids: list[str]) -> dict[str, dict] | None: ...

    def close(self) -> None: ...


class BackgroundPushDispatcher:
    """Entrega las notificaciones push en segundo plano y olvida los tokens inválidos."""

    def __init__(
        self,
        sender: PushSender,
        forget_tokens: Callable[[list[str]], None],
        executor: Executor | None = None,
    ) -> None:
        # Cliente que habla con Expo.
        self._sender = sender
        # Función que borra de la base los tokens que Expo ya no acepta.
        self._forget_tokens = forget_tokens
        # Hilo(s) donde se hace el envío. Las pruebas pasan uno que ejecuta en el momento.
        self._executor = executor or ThreadPoolExecutor(max_workers=PUSH_WORKER_THREADS, thread_name_prefix="push")

    def push(self, messages: list[PushMessage]) -> None:
        """Encola el envío y vuelve de inmediato."""
        if messages:
            self._executor.submit(self._deliver, messages)

    def _deliver(self, messages: list[PushMessage]) -> None:
        """Envía los mensajes y borra los tokens de teléfonos que desinstalaron la app."""
        try:
            invalid_tokens = self._sender.send(messages)
            if invalid_tokens:
                self._forget_tokens(invalid_tokens)
                logger.info("Se borraron %d tokens push que ya no son válidos", len(invalid_tokens))
        except Exception:
            # Un fallo aquí no debe tumbar el hilo de envío ni afectar a la API.
            logger.exception("Falló el envío de notificaciones push")

    def receipts(self, ticket_ids: list[str]) -> dict[str, dict] | None:
        """Pide a Expo los recibos de esos tickets (lo usa la revisión periódica)."""
        return self._sender.receipts(ticket_ids)

    def close(self) -> None:
        """Espera a que terminen los envíos pendientes y cierra el cliente (al apagar la API)."""
        self._executor.shutdown(wait=True)
        self._sender.close()


class DisabledPushDispatcher:
    """Se usa cuando PUSH_NOTIFICATIONS_ENABLED=false: no envía nada."""

    def push(self, messages: list[PushMessage]) -> None:
        """Descarta los mensajes; los avisos siguen guardándose en la bandeja de la app."""
        if messages:
            logger.debug("Push desactivado: se omiten %d notificaciones", len(messages))

    def close(self) -> None:
        """No hay nada que cerrar."""
