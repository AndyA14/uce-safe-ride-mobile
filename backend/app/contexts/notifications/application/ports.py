"""Puertos del contexto de avisos: lo que necesita de otros contextos y de servicios externos."""

from dataclasses import dataclass, field
from typing import Protocol
from uuid import UUID


class DriverAccounts(Protocol):
    """Traduce un conductor (contexto fleet) a su cuenta de usuario para enviarle avisos."""

    def user_id_of_driver(self, driver_id: UUID) -> UUID | None: ...


class RouteNames(Protocol):
    """Obtiene el nombre de una ruta (contexto transit) para escribirlo en el aviso."""

    def name_of(self, route_id: UUID) -> str | None: ...


class AdminAccounts(Protocol):
    """Cuentas de la central de transporte (administradores activos, contexto identity).

    Reciben los avisos de incidencias y alertas SOS.
    """

    def active_admin_ids(self) -> list[UUID]: ...


class StopNames(Protocol):
    """Obtiene el nombre de una parada (contexto transit) para escribirlo en el aviso."""

    def name_of(self, stop_id: UUID) -> str | None: ...


class RouteFollowers(Protocol):
    """Estudiantes que siguen una ruta (la tienen en favoritas, contexto riders)."""

    def of_route(self, route_id: UUID) -> list[UUID]: ...


@dataclass(frozen=True, kw_only=True)
class PushMessage:
    """Notificación push para un teléfono concreto (lo que se entrega a Expo)."""

    # Token de Expo del teléfono que recibe la notificación.
    to: str
    # Título y texto que se muestran en la notificación del sistema.
    title: str
    body: str
    # Datos extra que la app recibe al tocar la notificación (por ejemplo, el id del viaje).
    data: dict[str, str] = field(default_factory=dict)


class PushGateway(Protocol):
    """Puerto de salida para enviar notificaciones push.

    El envío es "dispara y olvida": no debe bloquear ni fallar el caso de uso. Si un teléfono
    ya no acepta notificaciones, la implementación se encarga de olvidar su token.
    """

    def push(self, messages: list[PushMessage]) -> None:
        """Entrega los mensajes (en segundo plano) y vuelve de inmediato."""

    def close(self) -> None:
        """Termina los envíos pendientes y libera conexiones (al apagar la API)."""
