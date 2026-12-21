"""Recibos de Expo: confirmar si cada notificación push llegó de verdad al teléfono.

Al enviar, Expo responde un *ticket* por notificación aceptada. Que lo acepte no significa
que llegó: el envío a Google (FCM) o Apple (APNs) ocurre después. Unos 15 minutos más tarde
se le pide a Expo el *recibo* de cada ticket:

- ``ok``: llegó. El ticket se borra.
- ``DeviceNotRegistered``: el teléfono desinstaló la app o quitó el permiso. Se borra su
  token para no seguir enviándole.
- Otro error (mensaje muy grande, demasiados envíos, credenciales): se registra en el log.
- Sin recibo después de 24 horas (Expo ya no lo guarda): el ticket vence y se borra.

Documentación: https://docs.expo.dev/push-notifications/sending-notifications/#push-receipts
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum

# Espera recomendada por Expo antes de pedir los recibos.
RECEIPT_DELAY = timedelta(minutes=15)
# Expo guarda los recibos 24 horas: después ya no hay nada que preguntar.
RECEIPT_TTL = timedelta(hours=24)
# Expo acepta hasta 1000 ids de tickets por petición de recibos.
MAX_RECEIPTS_PER_REQUEST = 1000
# Error del recibo cuando el teléfono ya no acepta notificaciones.
DEVICE_NOT_REGISTERED = "DeviceNotRegistered"


@dataclass(frozen=True)
class PushTicket:
    """Notificación que Expo aceptó y cuyo recibo falta revisar."""

    # Id del ticket que devolvió Expo.
    ticket_id: str
    # Token del teléfono al que iba (para borrarlo si ya no está registrado).
    token: str
    sent_at: datetime


class ReceiptOutcome(StrEnum):
    # Llegó al teléfono.
    DELIVERED = "DELIVERED"
    # El teléfono ya no está registrado: hay que olvidar su token.
    DEVICE_GONE = "DEVICE_GONE"
    # Otro error de entrega (solo se registra).
    FAILED = "FAILED"
    # Sin recibo y ya pasaron 24 horas.
    EXPIRED = "EXPIRED"
    # Sin recibo todavía: se pregunta en la siguiente vuelta.
    PENDING = "PENDING"


def outcome_of(ticket: PushTicket, receipt: dict | None, now: datetime) -> ReceiptOutcome:
    """Qué hacer con un ticket según su recibo (``None`` si Expo todavía no lo tiene)."""
    if receipt is None:
        return ReceiptOutcome.EXPIRED if now - ticket.sent_at >= RECEIPT_TTL else ReceiptOutcome.PENDING
    if receipt.get("status") == "ok":
        return ReceiptOutcome.DELIVERED
    if (receipt.get("details") or {}).get("error") == DEVICE_NOT_REGISTERED:
        return ReceiptOutcome.DEVICE_GONE
    return ReceiptOutcome.FAILED
