"""Caso de uso: revisar los recibos de Expo de las notificaciones ya enviadas."""

import logging
from collections import Counter
from collections.abc import Callable
from datetime import datetime

from app.contexts.notifications.domain.push_receipts import (
    MAX_RECEIPTS_PER_REQUEST,
    RECEIPT_DELAY,
    ReceiptOutcome,
    outcome_of,
)
from app.contexts.notifications.domain.repository import PushDeviceRepository, PushTicketRepository
from app.shared.domain.time import utc_now

logger = logging.getLogger(__name__)

# Pide a Expo los recibos de esos ids. Devuelve {id: recibo} con los que ya tiene, o None si
# Expo no respondió (en ese caso no se toca ningún ticket y se reintenta en la siguiente vuelta).
ReceiptFetcher = Callable[[list[str]], dict[str, dict] | None]


class PushReceiptChecker:
    def __init__(
        self,
        tickets: PushTicketRepository,
        devices: PushDeviceRepository,
        fetch: ReceiptFetcher,
        commit: Callable[[], None],
    ) -> None:
        self._tickets = tickets
        self._devices = devices
        self._fetch = fetch
        # Confirma los cambios (no hay eventos de dominio, basta con la sesión).
        self._commit = commit

    def run(self, now: datetime | None = None) -> Counter:
        """Revisa los tickets con más de 15 minutos. Devuelve cuántos hubo de cada resultado."""
        now = now or utc_now()
        due = self._tickets.sent_before(now - RECEIPT_DELAY, limit=MAX_RECEIPTS_PER_REQUEST)
        totals: Counter = Counter()
        if not due:
            return totals
        receipts = self._fetch([t.ticket_id for t in due])
        if receipts is None:
            return totals
        finished: list[str] = []
        gone_tokens: list[str] = []
        for ticket in due:
            receipt = receipts.get(ticket.ticket_id)
            outcome = outcome_of(ticket, receipt, now)
            totals[outcome] += 1
            if outcome is ReceiptOutcome.PENDING:
                continue
            finished.append(ticket.ticket_id)
            if outcome is ReceiptOutcome.DEVICE_GONE:
                gone_tokens.append(ticket.token)
            elif outcome is ReceiptOutcome.FAILED:
                logger.warning(
                    "Expo no entregó una notificación push: %s (%s)",
                    receipt.get("message"),
                    (receipt.get("details") or {}).get("error"),
                )
        self._tickets.delete(finished)
        if gone_tokens:
            removed = self._devices.delete_tokens(gone_tokens)
            logger.info("Recibos de Expo: se borraron %d tokens de teléfonos sin la app", removed)
        self._commit()
        return totals
