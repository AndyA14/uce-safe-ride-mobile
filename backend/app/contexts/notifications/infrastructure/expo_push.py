"""Cliente del servicio Expo Push, que entrega las notificaciones a Android (FCM) e iOS (APNs).

Expo hace de intermediario: el servidor solo envía el token de Expo de cada teléfono, sin
manejar credenciales de Google ni de Apple. Documentación:
https://docs.expo.dev/push-notifications/sending-notifications/
"""

import logging
from collections.abc import Iterator

import httpx

from app.contexts.notifications.application.ports import PushMessage

logger = logging.getLogger(__name__)

# Dirección del servicio de envío de Expo.
EXPO_PUSH_URL = "https://exp.host/--/api/v2/push/send"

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
    ) -> None:
        # Cabeceras comunes. El access token solo es obligatorio si en el panel de Expo se
        # activó "Enhanced push security"; sin él, cualquiera con el token podría enviar.
        headers = {"Accept": "application/json", "Accept-Encoding": "gzip, deflate"}
        if access_token:
            headers["Authorization"] = f"Bearer {access_token}"
        # ``transport`` permite que las pruebas simulen a Expo sin salir a internet.
        self._http = httpx.Client(headers=headers, timeout=timeout, transport=transport)

    def send(self, messages: list[PushMessage]) -> list[str]:
        """Envía las notificaciones y devuelve los tokens que Expo rechazó por no estar registrados.

        Nunca lanza excepciones: un fallo de red o de Expo se registra en el log y se
        continúa con el siguiente grupo, porque la notificación push es un extra (el aviso
        ya quedó guardado en la bandeja de la app).
        """
        invalid_tokens: list[str] = []
        for chunk in _chunks(messages, MAX_MESSAGES_PER_REQUEST):
            invalid_tokens.extend(self._send_chunk(chunk))
        return invalid_tokens

    def _send_chunk(self, chunk: list[PushMessage]) -> list[str]:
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
