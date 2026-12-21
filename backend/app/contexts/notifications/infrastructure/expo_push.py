"""Cliente del servicio Expo Push, que entrega las notificaciones a Android (FCM) e iOS (APNs).

Expo hace de intermediario: el servidor solo envía el token de Expo de cada teléfono, sin
manejar credenciales de Google ni de Apple. Documentación:
https://docs.expo.dev/push-notifications/sending-notifications/
"""

import logging
from collections.abc import Callable, Iterator

import httpx

from app.contexts.notifications.application.ports import PushMessage
from app.contexts.notifications.domain.push_receipts import MAX_RECEIPTS_PER_REQUEST, PushTicket
from app.shared.domain.time import utc_now

logger = logging.getLogger(__name__)

# Dirección del servicio de envío de Expo.
EXPO_PUSH_URL = "https://exp.host/--/api/v2/push/send"
# Dirección donde se piden los recibos (si cada notificación llegó de verdad).
EXPO_RECEIPTS_URL = "https://exp.host/--/api/v2/push/getReceipts"

# Expo acepta como máximo 100 notificaciones por petición.
MAX_MESSAGES_PER_REQUEST = 100

# Error que devuelve Expo cuando el teléfono desinstaló la app o revocó el permiso.
# Esos tokens ya no sirven y hay que borrarlos para no seguir enviándoles.
DEVICE_NOT_REGISTERED = "DeviceNotRegistered"

# Tiempo máximo de espera por petición (segundos) para no dejar hilos colgados.
DEFAULT_TIMEOUT_SECONDS = 10.0


def _chunks(messages: list[PushMessage], size: int) -> Iterator[list[PushMessage]]:
    """Divide la lista en grupos de ``size`` elementos (el último puede ser más corto)."""
    for start in range(0, len(messages), size):
        yield messages[start : start + size]


def _to_payload(message: PushMessage) -> dict:
    """Convierte el mensaje al formato JSON que espera Expo."""
    return {
        "to": message.to,
        "title": message.title,
        "body": message.body,
        "data": message.data,
        # Sonido por defecto del sistema y prioridad alta para que llegue aunque el
        # teléfono esté en reposo (los avisos de viajes son urgentes).
        "sound": "default",
        "priority": "high",
    }


class ExpoPushClient:
    """Envía notificaciones a Expo y devuelve los tokens que ya no son válidos."""

    def __init__(
        self,
        access_token: str | None = None,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        transport: httpx.BaseTransport | None = None,
        ticket_sink: Callable[[list[PushTicket]], None] | None = None,
    ) -> None:
        # Cabeceras comunes. El access token solo es obligatorio si en el panel de Expo se
        # activó "Enhanced push security"; sin él, cualquiera con el token podría enviar.
        headers = {"Accept": "application/json", "Accept-Encoding": "gzip, deflate"}
        if access_token:
            headers["Authorization"] = f"Bearer {access_token}"
        # ``transport`` permite que las pruebas simulen a Expo sin salir a internet.
        self._http = httpx.Client(headers=headers, timeout=timeout, transport=transport)
        # Dónde se guardan los tickets aceptados para revisar su recibo después (opcional).
        self._ticket_sink = ticket_sink

    def send(self, messages: list[PushMessage]) -> list[str]:
        """Envía las notificaciones y devuelve los tokens que Expo rechazó por no estar registrados.

        Nunca lanza excepciones: un fallo de red o de Expo se registra en el log y se
        continúa con el siguiente grupo, porque la notificación push es un extra (el aviso
        ya quedó guardado en la bandeja de la app).
        """
        invalid_tokens: list[str] = []
        tickets: list[PushTicket] = []
        for chunk in _chunks(messages, MAX_MESSAGES_PER_REQUEST):
            invalid_tokens.extend(self._send_chunk(chunk, tickets))
        if tickets and self._ticket_sink is not None:
            try:
                self._ticket_sink(tickets)
            except Exception:
                # Sin los tickets solo se pierde la confirmación de entrega, no la notificación.
                logger.exception("No se pudieron guardar %d tickets de Expo", len(tickets))
        return invalid_tokens

    def receipts(self, ticket_ids: list[str]) -> dict[str, dict] | None:
        """Pide a Expo los recibos de esos tickets: {id: recibo} con los que ya tiene.

        Devuelve None si Expo no respondió bien, para no tomar decisiones con datos a medias.
        """
        found: dict[str, dict] = {}
        for start in range(0, len(ticket_ids), MAX_RECEIPTS_PER_REQUEST):
            ids = ticket_ids[start : start + MAX_RECEIPTS_PER_REQUEST]
            try:
                response = self._http.post(EXPO_RECEIPTS_URL, json={"ids": ids})
                response.raise_for_status()
                found.update(response.json().get("data") or {})
            except (httpx.HTTPError, ValueError):
                logger.exception("No se pudieron pedir %d recibos a Expo", len(ids))
                return None
        return found

    def _send_chunk(self, chunk: list[PushMessage], tickets: list[PushTicket]) -> list[str]:
        """Envía un grupo de hasta 100 mensajes y revisa la respuesta de cada uno."""
        try:
            response = self._http.post(EXPO_PUSH_URL, json=[_to_payload(m) for m in chunk])
        except httpx.HTTPError:
            # Sin conexión, tiempo de espera agotado, error de DNS...
            logger.exception("No se pudieron enviar %d notificaciones push a Expo", len(chunk))
            return []

        # Errores de la petición completa (código 4xx/5xx): Expo explica el motivo en el
        # cuerpo, en la lista "errors" (por ejemplo TOO_MANY_REQUESTS o UNAUTHORIZED).
        if response.is_error:
            logger.error("Expo rechazó la petición de push (%s): %s", response.status_code, response.text[:500])
            return []

        try:
            body = response.json()
        except ValueError:
            logger.error("Expo respondió algo que no es JSON: %s", response.text[:500])
            return []

        # Expo responde un "ticket" por mensaje, en el mismo orden en que se enviaron.
        invalid_tokens = []
        for message, ticket in zip(chunk, body.get("data", []), strict=False):
            if ticket.get("status") == "ok":
                # El recibo se pide más tarde con el id del ticket.
                if ticket.get("id"):
                    tickets.append(PushTicket(ticket["id"], message.to, utc_now()))
                continue
            error = (ticket.get("details") or {}).get("error")
            if error == DEVICE_NOT_REGISTERED:
                invalid_tokens.append(message.to)
            else:
                logger.warning("Expo no aceptó una notificación push: %s (%s)", ticket.get("message"), error)
        return invalid_tokens

    def close(self) -> None:
        """Cierra las conexiones HTTP abiertas (se llama al apagar la API)."""
        self._http.close()
