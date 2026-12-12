from datetime import datetime
from uuid import UUID

from app.contexts.riders.application.ports import RouteChecker, StudentDirectory
from app.contexts.riders.domain.model import CustomRoute, FavouriteRoute, RiderProfile
from app.contexts.riders.domain.repository import RiderProfileRepository
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import NotFound
from app.shared.domain.geo import GeoPoint


class RiderService:
    def __init__(
        self,
        profiles: RiderProfileRepository,
        students: StudentDirectory,
        routes: RouteChecker,
        uow: UnitOfWork,
    ) -> None:
        self._profiles = profiles
        self._students = students
        self._routes = routes
        self._uow = uow

    def profile(self, user_id: UUID) -> RiderProfile:
        """Devuelve el perfil; lo crea la primera vez que el estudiante entra."""
        profile = self._profiles.get_by_user(user_id)
        if profile is None:
            name = self._students.full_name_of_student(user_id)
            if name is None:
                raise NotFound("Estudiante no encontrado")
            profile = RiderProfile(user_id=user_id, full_name=name)
            self._save(profile)
        return profile

    def update_contact(
        self,
        user_id: UUID,
        full_name: str | None = None,
        phone: str | None = None,
        faculty: str | None = None,
    ) -> RiderProfile:
        profile = self.profile(user_id)
        profile.update_contact(full_name=full_name, phone=phone, faculty=faculty)
        self._save(profile)
        return profile

    def add_favourite(self, user_id: UUID, route_id: UUID, alias: str | None) -> FavouriteRoute:
        if not self._routes.is_active_route(route_id):
            raise NotFound("Ruta no encontrada")
        profile = self.profile(user_id)
        favourite = profile.add_favourite(route_id, alias)
        self._save(profile)
        return favourite

    def remove_favourite(self, user_id: UUID, route_id: UUID) -> None:
        profile = self.profile(user_id)
        profile.remove_favourite(route_id)
        self._save(profile)

    def add_custom_route(self, user_id: UUID, name: str, origin: GeoPoint, destination: GeoPoint) -> CustomRoute:
        profile = self.profile(user_id)
        route = profile.add_custom_route(name, origin, destination)
        self._save(profile)
        return route

    def update_custom_route(self, user_id: UUID, route_id: UUID, **changes) -> CustomRoute:
        profile = self.profile(user_id)
        route = profile.update_custom_route(route_id, **changes)
        self._save(profile)
        return route

    def remove_custom_route(self, user_id: UUID, route_id: UUID) -> None:
        profile = self.profile(user_id)
        profile.remove_custom_route(route_id)
        self._save(profile)

    def register_trip(self, user_id: UUID, route_id: UUID, when: datetime) -> None:
        """Reacciona al abordaje (evento PassengerBoarded del contexto trips)."""
        profile = self._profiles.get_by_user(user_id)
        if profile is None:
            name = self._students.full_name_of_student(user_id)
            if name is None:
                return
            profile = RiderProfile(user_id=user_id, full_name=name)
        profile.register_trip_on(route_id, when)
        self._save(profile)

    def _save(self, profile: RiderProfile) -> None:
        self._profiles.save(profile)
        self._uow.commit()
