"""Adaptadores hacia otros contextos (capa anticorrupción)."""

from collections import defaultdict
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.devices.infrastructure.orm import DeviceRecord
from app.contexts.fleet.infrastructure.orm import DriverRecord
from app.contexts.inspections.application.ports import CheckTrip
from app.contexts.trips.infrastructure.orm import TripRecord
from app.shared.domain.time import as_utc


class TripsCheckTrips:
    """Lee el viaje (trips) y la cuenta de su conductor (fleet)."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def trip_for_check(self, trip_id: UUID) -> CheckTrip | None:
        row = self._session.execute(
            select(TripRecord.id, TripRecord.vehicle_id, TripRecord.driver_id, DriverRecord.user_id, TripRecord.status)
            .join(DriverRecord, DriverRecord.id == TripRecord.driver_id)
            .where(TripRecord.id == trip_id)
        ).first()
        if row is None:
            return None
        return CheckTrip(trip_id=row[0], vehicle_id=row[1], driver_id=row[2], driver_user_id=row[3], status=row[4])


class DevicesVehicleDevices:
    """Equipos IoT habilitados instalados en el bus (devices)."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def last_signals(self, vehicle_id: UUID) -> dict[str, list[datetime | None]]:
        rows = self._session.execute(
            select(DeviceRecord.kind, DeviceRecord.last_seen_at).where(
                DeviceRecord.vehicle_id == vehicle_id, DeviceRecord.enabled.is_(True)
            )
        ).all()
        signals: dict[str, list[datetime | None]] = defaultdict(list)
        for kind, last_seen in rows:
            signals[kind].append(as_utc(last_seen) if last_seen else None)
        return dict(signals)
