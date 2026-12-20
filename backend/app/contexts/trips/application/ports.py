from typing import Protocol
from uuid import UUID


class RouteCatalog(Protocol):
    """Lo que trips necesita de transit."""

    def stops_of_operable_route(self, route_id: UUID) -> list[UUID]:
        """Paradas en orden. Lanza un error de dominio si la ruta no existe o no opera."""
        ...

    def stops_of_route(self, route_id: UUID) -> list[UUID]: ...


class DepartureClearance(Protocol):
    """Lo que trips necesita del chequeo previo (contexto inspections)."""

    def ensure_cleared(self, trip_id: UUID) -> None:
        """Lanza BusinessRuleViolation si el viaje no tiene un chequeo previo aprobado y vigente."""
        ...


class FleetOperations(Protocol):
    """Lo que trips necesita de fleet. Comparte la transacción del caso de uso."""

    def capacity_for_scheduling(self, vehicle_id: UUID) -> int: ...

    def ensure_driver_exists(self, driver_id: UUID) -> None: ...

    def driver_id_of_user(self, user_id: UUID) -> UUID | None: ...

    def begin_trip(self, driver_id: UUID, vehicle_id: UUID) -> None: ...

    def end_trip(self, driver_id: UUID, vehicle_id: UUID) -> None: ...


class RiderEligibility(Protocol):
    """Lo que trips necesita saber de la conducta del estudiante (contexto conduct)."""

    def ensure_can_reserve(self, student_id: UUID) -> None:
        """Lanza BusinessRuleViolation si la cuenta está suspendida."""
        ...
