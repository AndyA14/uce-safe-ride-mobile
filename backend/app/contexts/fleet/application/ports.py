from typing import Protocol
from uuid import UUID

from app.shared.domain.roles import Role


class UserDirectory(Protocol):
    """Consulta a identity: rol de una cuenta activa (None si no existe o está inactiva)."""

    def active_role_of(self, user_id: UUID) -> Role | None: ...


class VehicleTrips(Protocol):
    """Consulta y ajuste de los viajes de un vehículo en trips. Comparte la transacción."""

    def limit_capacity_of_open_trips(self, vehicle_id: UUID, capacity: int) -> None:
        """Baja la capacidad de los viajes abiertos del vehículo. Lanza un error de dominio
        si alguno ya tiene más reservas que ``capacity``."""
        ...
