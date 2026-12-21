from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from app.contexts.notifications.application.ports import (
    AdminAccounts,
    DriverAccounts,
    PushGateway,
    PushMessage,
    RouteFollowers,
    RouteNames,
    StopNames,
)
from app.contexts.notifications.domain.model import DevicePlatform, Notification, NotificationKind, PushDevice
from app.contexts.notifications.domain.repository import (
    MessageTemplateRepository,
    NotificationRepository,
    PushDeviceRepository,
)
from app.contexts.notifications.domain.templates import render, spec_of
from app.shared.application.unit_of_work import UnitOfWork
from app.shared.domain.errors import NotFound, PermissionDenied
from app.shared.domain.time import LOCAL_TZ

# Motivos de los reportes de pasajeros, como se leen en los avisos.
_REASONS = {
    "DRUNK": "estado etílico",
    "AGGRESSION": "agresión",
    "HARASSMENT": "acoso",
    "DAMAGE": "daños",
    "OTHER": "mala conducta",
}


def _hhmm(when: datetime) -> str:
    return when.strftime("%d/%m %H:%M UTC")


# Nombre en español de cada tipo de incidencia (los valores de IncidentKind del contexto
# safety), para escribirlo en los avisos.
INCIDENT_LABELS = {
    "SOS": "Alerta SOS",
    "TRAFFIC": "Tráfico",
    "MECHANICAL": "Falla mecánica",
    "PASSENGER": "Problema con un pasajero",
    "ACCIDENT": "Accidente",
    "WEATHER": "Clima",
}

# Cómo se nombra a quien reportó en el aviso a la central (valores de Role).
REPORTER_LABELS = {"DRIVER": "El conductor", "STUDENT": "Un estudiante"}


def _incident_label(kind: str) -> str:
    """Nombre legible del tipo de incidencia (si llega uno nuevo, se usa tal cual)."""
    return INCIDENT_LABELS.get(kind, kind)


class NotificationService:
    def __init__(
        self,
        notifications: NotificationRepository,
        uow: UnitOfWork,
        drivers: DriverAccounts | None = None,
        routes: RouteNames | None = None,
        devices: PushDeviceRepository | None = None,
        push: PushGateway | None = None,
        admins: AdminAccounts | None = None,
        followers: RouteFollowers | None = None,
        stops: StopNames | None = None,
        templates: MessageTemplateRepository | None = None,
    ) -> None:
        self._notifications = notifications
        self._uow = uow
        self._drivers = drivers
        self._routes = routes
        # Teléfonos registrados y canal de envío push. Son opcionales: la bandeja de
        # avisos funciona sin ellos (por ejemplo, en los endpoints que solo leen).
        self._devices = devices
        self._push = push
        # Administradores que reciben los avisos de incidencias y SOS.
        self._admins = admins
        # Estudiantes que siguen cada ruta (favoritas): reciben los avisos de salida.
        self._followers = followers
        # Nombres de las paradas, para "llega a La Prensa".
        self._stops = stops
        # Plantillas publicadas por la central; sin ellas se usa el texto de siempre.
        self._templates = templates

    # ---- Bandeja del usuario ----
    def inbox(self, user_id: UUID, unread_only: bool = False, limit: int = 50) -> list[Notification]:
        return self._notifications.list_for(user_id, unread_only, max(1, min(limit, 100)))

    def unread_count(self, user_id: UUID) -> int:
        return self._notifications.unread_count(user_id)

    def mark_read(self, user_id: UUID, notification_id: UUID) -> Notification:
        notification = self._notifications.get(notification_id)
        if notification is None:
            raise NotFound("Aviso no encontrado")
        if notification.recipient_id != user_id:
            raise PermissionDenied("Este aviso no es tuyo")
        notification.mark_read()
        self._notifications.save(notification)
        self._uow.commit()
        return notification

    def mark_all_read(self, user_id: UUID) -> int:
        updated = self._notifications.mark_all_read(user_id)
        self._uow.commit()
        return updated

    # ---- Reacciones a eventos de viajes ----
    def notify_trip_assigned(self, driver_id: UUID, trip_id: UUID, route_id: UUID, departure: datetime) -> None:
        user_id = self._drivers.user_id_of_driver(driver_id) if self._drivers else None
        if user_id is None:
            return
        self._send(
            [user_id],
            NotificationKind.TRIP_ASSIGNED,
            "Tienes un viaje asignado",
            f"Ruta {self._route(route_id)}, salida {_hhmm(departure)}.",
            {"trip_id": str(trip_id)},
        )

    def notify_seat_reserved(self, student_id: UUID, trip_id: UUID, route_id: UUID, departure: datetime) -> None:
        self._send_templated(
            [student_id],
            NotificationKind.SEAT_RESERVED,
            {"ruta": self._route(route_id), "hora": _hhmm(departure)},
            {"trip_id": str(trip_id)},
        )

    def notify_trip_started(self, students: Iterable[UUID], trip_id: UUID, route_id: UUID) -> None:
        self._send_templated(
            students, NotificationKind.TRIP_STARTED, {"ruta": self._route(route_id)}, {"trip_id": str(trip_id)}
        )

    def notify_route_departed(self, trip_id: UUID, route_id: UUID, already_notified: Iterable[UUID] = ()) -> None:
        """Avisa a quienes tienen la ruta en favoritas que salió un bus.

        ``already_notified`` son los estudiantes con reserva en el viaje: ya recibieron
        "Tu bus ya salió" y no se les manda un segundo aviso.
        """
        if self._followers is None:
            return
        skip = set(already_notified)
        recipients = [user_id for user_id in self._followers.of_route(route_id) if user_id not in skip]
        self._send_templated(
            recipients,
            NotificationKind.ROUTE_DEPARTED,
            {"ruta": self._route(route_id)},
            {"trip_id": str(trip_id), "route_id": str(route_id)},
        )

    def notify_bus_approaching(
        self, student_id: UUID, trip_id: UUID, route_id: UUID, stop_id: UUID, eta_seconds: int
    ) -> None:
        """Avisa al estudiante que su bus está por llegar a su parada."""
        # Se redondea hacia arriba y como mínimo 1 minuto ("en 0 min" no tiene sentido).
        minutes = max(1, -(-eta_seconds // 60))
        stop = (self._stops.name_of(stop_id) if self._stops else None) or "tu parada"
        self._send_templated(
            [student_id],
            NotificationKind.BUS_APPROACHING,
            {"ruta": self._route(route_id), "parada": stop, "minutos": str(minutes)},
            {"trip_id": str(trip_id), "stop_id": str(stop_id)},
        )

    def notify_driver_announcement(
        self,
        trip_id: UUID,
        route_id: UUID,
        kind: str,
        passengers: Iterable[UUID],
        delay_minutes: int | None = None,
        reason: str | None = None,
    ) -> None:
        """Reenvía el aviso del conductor a quienes tienen reserva y a quienes siguen la ruta.

        ``kind`` es un valor de AnnouncementKind (contexto trips).
        """
        route = self._route(route_id)
        if kind == "DEPARTING_SOON":
            title, body = "Tu bus sale en 5 minutos", f"El bus de la ruta {route} está por salir. Ve a tu parada."
        elif kind == "DELAYED":
            title = f"Retraso en la ruta {route}"
            body = f"El bus va con unos {delay_minutes} min de retraso" + (f": {reason}." if reason else ".")
        elif kind == "ARRIVED_UCE":
            title, body = "El bus llegó a la UCE", f"El bus de la ruta {route} llegó a la UCE."
        elif kind == "LAST_TRIP":
            title, body = "Último viaje de la noche", f"Este es el último bus de la ruta {route} por hoy."
        else:
            # Un tipo nuevo que todavía no tiene texto propio no se envía con un mensaje genérico.
            return
        followers = self._followers.of_route(route_id) if self._followers else []
        # Primero los pasajeros del viaje y luego los seguidores; _send quita los repetidos.
        self._send(
            [*passengers, *followers],
            NotificationKind.DRIVER_ANNOUNCEMENT,
            title,
            body,
            {"trip_id": str(trip_id), "route_id": str(route_id), "announcement": kind},
        )

    def notify_trip_cancelled(self, students: Iterable[UUID], trip_id: UUID, route_id: UUID, reason: str) -> None:
        self._send_templated(
            students,
            NotificationKind.TRIP_CANCELLED,
            {"ruta": self._route(route_id), "motivo": reason},
            {"trip_id": str(trip_id)},
        )

    def notify_trip_reminder(
        self, student_id: UUID, reminder_id: UUID, route_id: UUID, stop_id: UUID, direction: str, at: str
    ) -> None:
        """Recordatorio de viaje: el bus de su ruta pasa pronto por su parada."""
        stop = (self._stops.name_of(stop_id) if self._stops else None) or "tu parada"
        towards = "rumbo a la UCE" if direction == "TO_UCE" else "de salida de la UCE"
        self._send_templated(
            [student_id],
            NotificationKind.TRIP_REMINDER,
            {"ruta": self._route(route_id), "parada": stop, "hora": at, "sentido": towards},
            {"reminder_id": str(reminder_id), "route_id": str(route_id), "stop_id": str(stop_id)},
        )

    def notify_rate_trip(self, students: Iterable[UUID], trip_id: UUID, route_id: UUID) -> None:
        """Al terminar el viaje, invita a quienes lo hicieron a calificarlo."""
        self._send_templated(
            students, NotificationKind.RATE_TRIP, {"ruta": self._route(route_id)}, {"trip_id": str(trip_id)}
        )

    def notify_passenger_reported(self, report_id: UUID, reason: str, boarding_denied: bool) -> None:
        """Avisa a Seguridad que hay un reporte de pasajero por revisar."""
        label = _REASONS.get(reason, "mala conducta")
        boarding = "no lo dejó subir" if boarding_denied else "lo dejó subir"
        self._send(
            self._admin_ids(),
            NotificationKind.PASSENGER_REPORTED,
            "Nuevo reporte de pasajero",
            f"Un conductor reportó a un pasajero por {label} y {boarding}. Revísalo en Reportes de pasajeros.",
            {"report_id": str(report_id)},
        )

    def notify_conduct_warning(self, student_id: UUID, report_id: UUID, reason: str) -> None:
        """Advertencia al estudiante (sin suspensión)."""
        label = _REASONS.get(reason, "mala conducta")
        self._send(
            [student_id],
            NotificationKind.CONDUCT_WARNING,
            "Advertencia de Seguridad UCE",
            f"Recibimos un reporte por {label} en el bus. Esta vez es una advertencia; si se repite, "
            "tu cuenta puede ser suspendida.",
            {"report_id": str(report_id)},
        )

    def notify_account_suspended(self, student_id: UUID, suspension_id: UUID, reason: str, ends_at: datetime) -> None:
        """Suspensión de la cuenta: hasta cuándo, por qué y que puede apelar."""
        label = _REASONS.get(reason, "mala conducta")
        until = ends_at.astimezone(LOCAL_TZ).strftime("%d/%m/%Y")
        self._send(
            [student_id],
            NotificationKind.ACCOUNT_SUSPENDED,
            "Tu cuenta está suspendida",
            f"Por un reporte de {label}, no puedes reservar hasta el {until}. Si crees que es un error, apela.",
            {"suspension_id": str(suspension_id)},
        )

    def notify_appeal_submitted(self, appeal_id: UUID) -> None:
        """Avisa a Seguridad que hay una apelación que revisar en 48 horas."""
        self._send(
            self._admin_ids(),
            NotificationKind.APPEAL_SUBMITTED,
            "Nueva apelación",
            "Un estudiante apeló su suspensión. Hay que revisarla en 48 horas como máximo.",
            {"appeal_id": str(appeal_id)},
        )

    def notify_appeal_resolved(self, student_id: UUID, appeal_id: UUID, accepted: bool) -> None:
        """Resultado de la apelación."""
        body = (
            "Aceptamos tu apelación: tu suspensión se levantó y ya puedes reservar."
            if accepted
            else "Revisamos tu apelación y la suspensión se mantiene. Puedes ver el detalle en Tu cuenta."
        )
        self._send(
            [student_id],
            NotificationKind.APPEAL_RESOLVED,
            "Respuesta a tu apelación",
            body,
            {"appeal_id": str(appeal_id), "accepted": "true" if accepted else "false"},
        )

    def notify_missed_trip(self, students: Iterable[UUID], trip_id: UUID, route_id: UUID) -> None:
        self._send(
            students,
            NotificationKind.TRIP_MISSED,
            "No abordaste tu viaje",
            f"Tenías una reserva en la ruta {self._route(route_id)} y no se registró tu abordaje.",
            {"trip_id": str(trip_id)},
        )

    # ---- Reacciones a eventos de seguridad (incidencias y SOS) ----
    def notify_incident_reported(
        self, incident_id: UUID, kind: str, reporter_role: str, route_id: UUID | None, trip_id: UUID | None
    ) -> None:
        """Avisa a la central (todos los administradores activos) que llegó una incidencia."""
        where = f" en la ruta {self._route(route_id)}" if route_id else ""
        who = REPORTER_LABELS.get(reporter_role, "Un usuario")
        if kind == "SOS":
            title = "Alerta SOS"
            body = f"{who} pidió ayuda{where}. Revisa su ubicación y comunícate de inmediato."
        else:
            title = f"Nueva incidencia: {_incident_label(kind)}"
            body = f"{who} reportó una incidencia{where}."
        self._send(self._admin_ids(), NotificationKind.SAFETY_ALERT, title, body, _incident_data(incident_id, trip_id))

    def notify_vehicle_alert(
        self,
        alert_id: UUID,
        vehicle_id: UUID,
        trip_id: UUID | None,
        kind: str,
        value: float,
        zone_name: str | None = None,
    ) -> None:
        """Avisa a la central que se abrió una alerta automática de un bus."""
        texts = {
            "SPEEDING": ("Exceso de velocidad", f"Un bus va a {value:.0f} km/h. Comunícate con el conductor."),
            "GPS_LOST": ("GPS sin señal", f"Un bus en viaje no envía su posición hace {value:.0f} min."),
            "LOW_BATTERY": ("GPS con batería baja", f"Al equipo GPS de un bus le queda {value:.0f} % de batería."),
        }
        if kind == "RISK_ZONE":
            # El valor es el nivel de la zona: 1 bajo, 2 medio, 3 alto.
            level = {1: "bajo", 2: "medio", 3: "alto"}.get(round(value), "desconocido")
            place = f"«{zone_name}»" if zone_name else "una zona de riesgo"
            texts[kind] = ("Bus en zona de riesgo", f"Un bus en viaje entró en {place} (riesgo {level}).")
        if kind not in texts:
            return
        title, body = texts[kind]
        data = {"alert_id": str(alert_id), "vehicle_id": str(vehicle_id)}
        if trip_id:
            data["trip_id"] = str(trip_id)
        self._send(self._admin_ids(), NotificationKind.VEHICLE_ALERT, title, body, data)

    def notify_pre_trip_check_failed(
        self, check_id: UUID, trip_id: UUID, vehicle_id: UUID, failed_items: tuple[str, ...]
    ) -> None:
        """Avisa a la central que un bus no pasó el chequeo previo (no puede salir)."""
        names = {"BRAKES": "frenos", "LIGHTS": "luces", "TIRES": "llantas"}
        failures = [names.get(item, item.lower()) for item in failed_items]
        listed = failures[0] if len(failures) == 1 else ", ".join(failures[:-1]) + " y " + failures[-1]
        self._send(
            self._admin_ids(),
            NotificationKind.PRE_TRIP_CHECK_FAILED,
            "Bus no apto para salir",
            f"El conductor reportó fallas en {listed}. El viaje no puede iniciar hasta corregirlas.",
            {"check_id": str(check_id), "trip_id": str(trip_id), "vehicle_id": str(vehicle_id)},
        )

    def notify_incident_cancelled(self, incident_id: UUID, kind: str) -> None:
        """Avisa a la central que quien reportó canceló la incidencia (ya no hace falta atenderla)."""
        self._send(
            self._admin_ids(),
            NotificationKind.SAFETY_ALERT,
            f"{_incident_label(kind)} cancelada",
            "Quien la reportó indicó que ya no necesita ayuda.",
            _incident_data(incident_id),
        )

    def notify_incident_acknowledged(self, reporter_id: UUID, incident_id: UUID, kind: str) -> None:
        """Avisa a quien reportó que la central ya está atendiendo su incidencia."""
        what = "tu alerta SOS" if kind == "SOS" else "tu reporte"
        self._send(
            [reporter_id],
            NotificationKind.INCIDENT_UPDATE,
            "La central te está atendiendo",
            f"La central de transporte UCE recibió {what} y está actuando.",
            _incident_data(incident_id),
        )

    def notify_incident_resolved(self, reporter_id: UUID, incident_id: UUID, kind: str, note: str) -> None:
        """Avisa a quien reportó que la central cerró su incidencia, con la nota de cierre."""
        self._send(
            [reporter_id],
            NotificationKind.INCIDENT_UPDATE,
            f"{_incident_label(kind)} cerrada",
            f"La central cerró tu reporte: {note}",
            _incident_data(incident_id),
        )

    def notify_support_ticket_opened(self, ticket_id: UUID, subject: str) -> None:
        """Avisa a la central que alguien escribió a soporte."""
        self._send(
            self._admin_ids(),
            NotificationKind.SUPPORT_TICKET_OPENED,
            "Nueva consulta en soporte",
            subject,
            {"ticket_id": str(ticket_id)},
        )

    def notify_support_reply(self, requester_id: UUID, ticket_id: UUID, subject: str) -> None:
        """Avisa a quien escribió que la central le respondió."""
        self._send(
            [requester_id],
            NotificationKind.SUPPORT_REPLY,
            "La central te respondió",
            f"Sobre «{subject}». Abre la conversación para leerla.",
            {"ticket_id": str(ticket_id)},
        )

    def notify_support_closed(self, requester_id: UUID, ticket_id: UUID, subject: str) -> None:
        """Avisa a quien escribió que la central dio por resuelta su consulta."""
        self._send(
            [requester_id],
            NotificationKind.SUPPORT_CLOSED,
            "Consulta resuelta",
            f"La central cerró «{subject}». Si necesitas algo más, escríbenos de nuevo.",
            {"ticket_id": str(ticket_id)},
        )

    def notify_lost_item_found(self, student_id: UUID, report_id: UUID, description: str, pickup_place: str) -> None:
        """Avisa al estudiante que apareció su objeto y dónde retirarlo."""
        self._send(
            [student_id],
            NotificationKind.LOST_ITEM_FOUND,
            "¡Encontramos tu objeto!",
            f"«{description[:60]}». Retíralo en {pickup_place}.",
            {"report_id": str(report_id)},
        )

    def notify_lost_item_not_found(self, student_id: UUID, report_id: UUID, description: str) -> None:
        """Avisa al estudiante que la central dejó de buscar su objeto."""
        self._send(
            [student_id],
            NotificationKind.LOST_ITEM_NOT_FOUND,
            "Búsqueda terminada",
            f"No apareció «{description[:60]}». Si lo recuerdas mejor, escribe a la central.",
            {"report_id": str(report_id)},
        )

    def notify_auto_reserve_failed(self, student_id: UUID, trip_id: UUID, reason: str) -> None:
        """Avisa al suscrito que no se pudo reservar su asiento, y por qué."""
        self._send(
            [student_id],
            NotificationKind.AUTO_RESERVE_FAILED,
            "No pudimos reservar tu asiento",
            f"Tu horario semanal no reservó este viaje: {reason}",
            {"trip_id": str(trip_id)},
        )

    def send_one(self, recipient_id: UUID, kind: NotificationKind, title: str, body: str) -> None:
        """Envía un aviso ya redactado a una persona (por ejemplo, la prueba de una plantilla)."""
        self._send([recipient_id], kind, title, body, {"test": "true"})

    def _admin_ids(self) -> list[UUID]:
        """Administradores activos; lista vacía si no se configuró el adaptador."""
        return self._admins.active_admin_ids() if self._admins else []

    def _route(self, route_id: UUID) -> str:
        name = self._routes.name_of(route_id) if self._routes else None
        return name or "asignada"

    def _send_templated(
        self,
        recipients: Iterable[UUID],
        kind: NotificationKind,
        values: dict[str, str],
        data: dict[str, str],
    ) -> None:
        """Envía un aviso con plantilla: la versión publicada por la central o el texto de siempre."""
        title, body = self._texts_of(kind)
        self._send(recipients, kind, render(title, values), render(body, values), data)

    def _texts_of(self, kind: NotificationKind) -> tuple[str, str]:
        """Título y mensaje sin completar que corresponden a ese aviso."""
        template = self._templates.get(kind) if self._templates else None
        if template is not None and template.published_title is not None and template.published_body is not None:
            return template.published_title, template.published_body
        spec = spec_of(kind)
        return spec.default_title, spec.default_body

    def _send(
        self, recipients: Iterable[UUID], kind: NotificationKind, title: str, body: str, data: dict[str, str]
    ) -> None:
        """Guarda el aviso en la bandeja de cada destinatario y lo envía por push.

        ``data`` son los ids que la app usa al tocar el aviso (``trip_id``, ``incident_id``).
        """
        unique = list(dict.fromkeys(recipients))
        if not unique:
            return
        self._notifications.add_many(
            [Notification(recipient_id=r, kind=kind, title=title, body=body, data=dict(data)) for r in unique]
        )
        self._uow.commit()
        # El aviso ya quedó guardado; ahora se avisa también al teléfono.
        self._push_to_phones(unique, title, body, {**data, "kind": kind.value})

    def _push_to_phones(self, recipients: list[UUID], title: str, body: str, data: dict[str, str]) -> None:
        """Envía la notificación push a todos los teléfonos registrados de los destinatarios."""
        if self._devices is None or self._push is None:
            return
        tokens_by_user = self._devices.tokens_of(recipients)
        messages = [
            PushMessage(to=token, title=title, body=body, data=data)
            for user_id in recipients
            for token in tokens_by_user.get(user_id, [])
        ]
        self._push.push(messages)


def _incident_data(incident_id: UUID, trip_id: UUID | None = None) -> dict[str, str]:
    """Datos del aviso de una incidencia: la app abre su detalle con ``incident_id``."""
    data = {"incident_id": str(incident_id)}
    if trip_id:
        data["trip_id"] = str(trip_id)
    return data


class PushDeviceService:
    """Casos de uso para registrar y quitar los teléfonos que reciben notificaciones push."""

    def __init__(self, devices: PushDeviceRepository, uow: UnitOfWork) -> None:
        # Repositorio de dispositivos y unidad de trabajo (confirma la transacción).
        self._devices = devices
        self._uow = uow

    def register(self, user_id: UUID, token: str, platform: DevicePlatform) -> PushDevice:
        """Registra el token del teléfono para el usuario actual.

        La app lo llama al iniciar sesión y cada vez que se abre, porque Expo puede cambiar
        el token. Si el token ya existía (mismo teléfono) se actualiza en vez de duplicarse.
        """
        device = self._devices.get_by_token(token.strip())
        if device is None:
            device = PushDevice(user_id=user_id, token=token, platform=platform)
        else:
            device.refresh(user_id, platform)
        self._devices.save(device)
        self._uow.commit()
        return device

    def my_devices(self, user_id: UUID) -> list[PushDevice]:
        """Lista los teléfonos registrados del usuario."""
        return self._devices.list_for(user_id)

    def unregister(self, user_id: UUID, device_id: UUID) -> None:
        """Quita un teléfono del usuario (por ejemplo, al cerrar sesión en él)."""
        device = self._devices.get(device_id)
        if device is None:
            raise NotFound("Dispositivo no encontrado")
        if device.user_id != user_id:
            raise PermissionDenied("Este dispositivo no es tuyo")
        self._devices.delete(device_id)
        self._uow.commit()
