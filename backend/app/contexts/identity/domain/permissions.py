"""Catálogo de lo que puede hacer cada rol (pestaña "Roles" de *Admin/Roles y accesos*).

Describe los permisos que la API ya aplica con sus dependencias (``StudentUser``,
``DriverUser``, ``AdminUser``, ``StaffReader``). Es la referencia para la pantalla y la
documentación; si se agrega un endpoint con otro alcance, hay que sumarlo aquí.
"""

from app.shared.domain.roles import Role

# Permisos por rol: (código, descripción).
ROLE_PERMISSIONS: dict[Role, tuple[tuple[str, str], ...]] = {
    Role.STUDENT: (
        ("routes.read", "Ver rutas, paradas y horarios"),
        ("tracking.read", "Seguir el bus en vivo"),
        ("trips.reserve", "Reservar y cancelar asiento"),
        ("trips.board", "Abordar con QR o código"),
        ("ratings.write", "Calificar sus viajes"),
        ("profile.manage", "Editar su perfil, favoritas y trayectos"),
        ("reminders.manage", "Programar recordatorios de viaje"),
        ("schedules.subscribe", "Suscribirse a horarios semanales"),
        ("notifications.read", "Ver su bandeja de avisos"),
        ("safety.sos", "Enviar SOS y reportar incidencias"),
        ("safety.contacts", "Gestionar contactos de confianza"),
        ("safety.share", "Compartir su viaje en vivo"),
        ("conduct.appeal", "Ver su suspensión y apelarla"),
        ("support.write", "Escribir a la central y reportar objetos perdidos"),
    ),
    Role.DRIVER: (
        ("routes.read", "Ver rutas y paradas"),
        ("driver.profile", "Ver y editar su ficha"),
        ("driver.availability", "Conectarse y cerrar turno"),
        ("trips.assigned", "Ver sus viajes asignados"),
        ("inspections.write", "Hacer el chequeo previo del bus"),
        ("trips.start", "Iniciar y terminar sus viajes"),
        ("trips.boarding", "Registrar abordajes"),
        ("tracking.write", "Enviar la ubicación del bus"),
        ("trips.announce", "Avisar demoras y estado del bus"),
        ("safety.incidents", "Reportar incidencias del viaje"),
        ("safety.sos", "Enviar SOS"),
        ("conduct.report", "Reportar pasajeros de su viaje"),
        ("ratings.read", "Ver su nota y comentarios"),
        ("reports.driver_day", "Ver el resumen de su jornada"),
        ("notifications.read", "Ver su bandeja de avisos"),
        ("support.write", "Escribir a la central y registrar objetos encontrados"),
        ("risk_zones.read", "Ver las zonas de riesgo en el mapa"),
    ),
    Role.SUPPORT: (
        ("dashboard.read", "Ver el panel y los reportes"),
        ("users.read", "Ver cuentas"),
        ("fleet.read", "Ver buses, conductores y dispositivos"),
        ("trips.read", "Ver viajes y posiciones"),
        ("monitoring.read", "Ver alertas de la flota y chequeos"),
        ("risk_zones.read", "Ver las zonas de riesgo en el mapa"),
        ("safety.read", "Ver incidencias"),
        ("conduct.read", "Ver reportes de pasajeros y apelaciones"),
        ("reports.export", "Descargar reportes en CSV y PDF"),
        ("templates.read", "Ver las plantillas de avisos"),
        ("support.reply", "Responder consultas de soporte y gestionar objetos perdidos"),
    ),
}

# El administrador puede todo lo de Soporte y además modificar.
ROLE_PERMISSIONS[Role.ADMIN] = ROLE_PERMISSIONS[Role.SUPPORT] + (
    ("users.manage", "Crear, editar y desactivar cuentas"),
    ("routes.manage", "Crear y editar rutas y paradas"),
    ("fleet.manage", "Gestionar buses y conductores"),
    ("devices.manage", "Registrar dispositivos IoT"),
    ("trips.manage", "Programar y cancelar viajes"),
    ("schedules.manage", "Crear y desactivar horarios semanales"),
    ("monitoring.resolve", "Cerrar alertas de la flota"),
    ("risk_zones.manage", "Dibujar, editar y desactivar zonas de riesgo"),
    ("safety.manage", "Atender y cerrar incidencias"),
    ("conduct.decide", "Advertir, suspender o descartar reportes"),
    ("conduct.appeals", "Resolver apelaciones"),
    ("security.access_log", "Ver el registro de accesos"),
    ("templates.manage", "Editar, probar y publicar plantillas de avisos"),
)

# Descripción corta de cada rol para la tarjeta.
ROLE_SUMMARIES: dict[Role, str] = {
    Role.STUDENT: "ver rutas, reservar, check-in",
    Role.DRIVER: "viajes, abordaje, avisos",
    Role.ADMIN: "gestión completa",
    Role.SUPPORT: "solo lectura",
}

# Nombre en español de cada rol.
ROLE_NAMES: dict[Role, str] = {
    Role.STUDENT: "Estudiante",
    Role.DRIVER: "Conductor",
    Role.ADMIN: "Administrador",
    Role.SUPPORT: "Soporte",
}
