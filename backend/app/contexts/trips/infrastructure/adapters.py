from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.conduct.infrastructure.repository import SqlAlchemySuspensionRepository
from app.contexts.fleet.infrastructure.repository import (
    SqlAlchemyDriverRepository,
    SqlAlchemyVehicleRepository,
)
from app.contexts.inspections.domain.model import CHECK_VALIDITY, CheckResult
from app.contexts.inspections.infrastructure.repository import SqlAlchemyPreTripCheckRepository
from app.contexts.transit.infrastructure.repository import SqlAlchemyRouteRepository
from app.shared.domain.errors import BusinessRuleViolation, NotFound
from app.shared.domain.time import LOCAL_TZ, utc_now


class TransitRouteCatalog:
    """Adaptador hacia transit (capa anticorrupción): solo expone ids de paradas."""

    def __init__(self, session: Session) -> None:
        self._routes = SqlAlchemyRouteRepository(session)

    def _route(self, route_id: UUID):
        route = self._routes.get(route_id)
        if route is None:
            raise NotFound("Ruta no encontrada")
        return route

    def stops_of_operable_route(self, route_id: UUID) -> list[UUID]:
        route = self._route(route_id)
        route.ensure_operable()
        return list(route.stop_ids)

    def stops_of_route(self, route_id: UUID) -> list[UUID]:
        return list(self._route(route_id).stop_ids)

    def name_of(self, route_id: UUID) -> str | None:
        """Nombre de la ruta para mostrarlo (None si no existe)."""
        route = self._routes.get(route_id)
        return route.name if route else None


class FleetOperationsAdapter:
    """Adaptador hacia fleet. Usa la misma sesión: viaje, conductor y vehículo
    cambian de estado en una sola transacción."""

    def __init__(self, session: Session) -> None:
        self._vehicles = SqlAlchemyVehicleRepository(session)
        self._drivers = SqlAlchemyDriverRepository(session)

    def _vehicle(self, vehicle_id: UUID):
        vehicle = self._vehicles.get(vehicle_id)
        if vehicle is None:
            raise NotFound("Vehículo no encontrado")
        return vehicle

    def _driver(self, driver_id: UUID):
        driver = self._drivers.get(driver_id)
        if driver is None:
            raise NotFound("Conductor no encontrado")
        return driver

    def capacity_for_scheduling(self, vehicle_id: UUID) -> int:
        vehicle = self._vehicle(vehicle_id)
        vehicle.ensure_schedulable()
        return vehicle.capacity

    def ensure_driver_exists(self, driver_id: UUID) -> None:
        self._driver(driver_id)

    def driver_id_of_user(self, user_id: UUID) -> UUID | None:
        driver = self._drivers.get_by_user(user_id)
        return driver.id if driver else None

    def begin_trip(self, driver_id: UUID, vehicle_id: UUID) -> None:
        driver, vehicle = self._driver(driver_id), self._vehicle(vehicle_id)
        driver.start_route(utc_now().date())
        vehicle.put_in_service()
        self._drivers.save(driver)
        self._vehicles.save(vehicle)

    def end_trip(self, driver_id: UUID, vehicle_id: UUID) -> None:
        driver, vehicle = self._driver(driver_id), self._vehicle(vehicle_id)
        driver.finish_route()
        vehicle.release()
        self._drivers.save(driver)
        self._vehicles.save(vehicle)


class InspectionsDepartureClearance:
    """Revisa el último chequeo previo del viaje (inspections) antes de dejarlo iniciar."""

    def __init__(self, session: Session) -> None:
        self._checks = SqlAlchemyPreTripCheckRepository(session)

    def ensure_cleared(self, trip_id: UUID) -> None:
        check = self._checks.latest_for_trip(trip_id)
        if check is None:
            raise BusinessRuleViolation("Haz el chequeo previo del bus antes de iniciar el viaje")
        if check.result is CheckResult.REJECTED:
            raise BusinessRuleViolation(
                "El bus no pasó el chequeo previo: corrige la falla y repite el chequeo, o pide otro bus a la central"
            )
        if not check.allows_departure():
            minutes = int(CHECK_VALIDITY.total_seconds() // 60)
            raise BusinessRuleViolation(f"El chequeo previo venció (vale {minutes} minutos): repítelo")


class ConductRiderEligibility:
    """Consulta en conduct si el estudiante tiene una suspensión vigente."""

    def __init__(self, session: Session) -> None:
        self._suspensions = SqlAlchemySuspensionRepository(session)

    def ensure_can_reserve(self, student_id: UUID) -> None:
        suspension = self._suspensions.active_of(student_id, utc_now())
        if suspension is not None:
            until = suspension.ends_at.astimezone(LOCAL_TZ).strftime("%d/%m/%Y %H:%M")
            raise BusinessRuleViolation(
                f"Tu cuenta está suspendida hasta el {until}: puedes ver rutas y horarios, pero no reservar"
            )
