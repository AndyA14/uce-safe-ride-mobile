# Backend de UCE Safe Ride

API del sistema de transporte estudiantil de la UCE. Es un **monolito modular con Domain-Driven Design**: un solo servicio FastAPI dividido en *bounded contexts* que no comparten modelos y se comunican por puertos y eventos de dominio. Si algún contexto necesita escalar por separado, se puede extraer a su propio servicio sin tocar su dominio.

## Cómo ejecutarlo

### Local (SQLite)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # define BOOTSTRAP_ADMIN_PASSWORD y la clave JWT
uvicorn app.main:app --reload
```
- Documentación interactiva: http://localhost:8000/docs
- Estado: `GET /health`
- Para el equipo de la app: [Guía de la API](GUIA_API.md) (sesión, errores, flujos por rol y canal en vivo).

### Docker (PostgreSQL)
```bash
cd backend
cp .env.example .env               # define BOOTSTRAP_ADMIN_PASSWORD (mínimo 12 caracteres)
docker compose up --build
```

### En un servicio en la nube
El `Dockerfile` sirve tal cual en Render, Railway o Fly.io: escucha en el puerto de `PORT` (8000 si no existe) y aplica las migraciones al arrancar. La `DATABASE_URL` que entregan esos servicios (`postgres://...` o `postgresql://...`) se acepta sin cambios.

Variables mínimas:

| Variable | Valor |
|---|---|
| `ENVIRONMENT` | `production` |
| `DATABASE_URL` | La del PostgreSQL del servicio |
| `JWT_SECRET_KEY` | Clave aleatoria larga: `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `BOOTSTRAP_ADMIN_EMAIL` y `BOOTSTRAP_ADMIN_PASSWORD` | Administrador inicial (contraseña propia de 12 caracteres o más) |
| `PUSH_NOTIFICATIONS_ENABLED` | `true` para enviar notificaciones push |
| `TRIP_SHARE_URL` | `https://<dominio>/api/v1/safety/shared` |

Con `ENVIRONMENT=production` la API no arranca si `JWT_SECRET_KEY` es la de ejemplo o si la contraseña del administrador es débil. El resto de variables están en `.env.example`. Con el backend en línea, la app usa `https://<dominio>/api/v1` y el canal en vivo `wss://<dominio>/api/v1/...`.

### Datos de prueba
Con la API corriendo, este comando crea paradas en Quito, dos rutas hacia la UCE, dos buses con su GPS, dos conductores, tres estudiantes y viajes programados desde mañana:
```bash
cd backend
python -m scripts.seed_demo --base-url http://localhost:8000
```
- Usa la API como cualquier cliente, así que también sirve contra un servidor desplegado (`--base-url https://...`).
- Entra con `BOOTSTRAP_ADMIN_EMAIL` y `BOOTSTRAP_ADMIN_PASSWORD` del `.env`, o con `--admin-email` y `--admin-password`.
- Las cuentas de prueba usan la contraseña `SafeRideDemo2026` (cámbiala con `--password`).
- Se puede ejecutar varias veces: no duplica nada. `--days` elige cuántos días de viajes crear.
- Las claves de los GPS se muestran solo al crearlos; `--rotate-keys` genera claves nuevas.

### Simulador de GPS
Sin hardware, este comando hace de GPS de un bus: recorre una ruta de prueba y envía la posición a `POST /devices/telemetry/location` con la clave del equipo, igual que el dispositivo real:
```bash
cd backend
python -m scripts.gps_simulator --device-key <clave del GPS> --route "Sur - UCE"
```
- La clave es la que muestra `seed_demo` (o `GPS_DEVICE_KEY` en el entorno). Las rutas son las del script de datos de prueba: `"Sur - UCE"` y `"Norte - UCE"`.
- Para ver al bus en el mapa en vivo, el conductor de ese bus debe tener el viaje en curso; si no, la posición se guarda sin viaje.
- `--speed` (km/h, por defecto 30; más de 50 abre una alerta de velocidad), `--interval` (segundos entre posiciones, por defecto 5), `--battery` (batería inicial; baja un punto cada 20 posiciones) y `--loop` (ida y vuelta hasta Ctrl+C).
- Envía la señal de vida al arrancar y cada 12 posiciones. Si la clave es inválida o el equipo está desactivado, se detiene con el motivo.

### Pruebas y estilo
```bash
pytest -q
ruff check . && ruff format --check .
```
Las pruebas usan SQLite en memoria. Con `TEST_DATABASE_URL` corren sobre otra base, por ejemplo la de Docker; cada prueba la vacía antes de empezar, así que no uses una base con datos que quieras conservar:
```bash
TEST_DATABASE_URL=postgresql+psycopg://usuario:clave@localhost:5432/safe_ride_test pytest -q
```
GitHub Actions corre lo mismo en cada PR que toca `backend/`: una vez sobre SQLite (job `test`) y otra sobre un PostgreSQL real, el motor de producción (job `tests-postgres`).

### Migraciones de la base (Alembic)
La API aplica sola las migraciones pendientes al arrancar (`alembic upgrade head`), así que con una base nueva o con la de Docker no hay que hacer nada. Las bases locales creadas antes con `create_all` también sirven: se marcan con la revisión inicial `0001` y no se pierden datos.

Cuando cambies un modelo ORM (`contexts/<contexto>/infrastructure/orm.py`), crea la migración en el mismo PR:
```bash
cd backend
alembic revision --autogenerate -m "agregar tarifa a los viajes"   # crea migrations/versions/<fecha>_<rev>_<nombre>.py
alembic upgrade head                                              # la aplica a tu base local
alembic downgrade -1                                              # la deshace si necesitas corregirla
```
Revisa y comenta el archivo generado antes de subirlo: `--autogenerate` no detecta todo (por ejemplo, el renombrado de columnas aparece como borrar y crear). `tests/test_migrations.py` falla si un modelo cambió sin migración o si dos ramas dejaron dos migraciones "últimas"; en ese caso se unen con `alembic merge heads`.

## Arquitectura

```
app/
├── main.py                 # create_app(): base de datos, bus de eventos, JWT, routers
├── event_handlers.py       # reacciones entre contextos (avisos, estadísticas, estado en vivo)
├── infrastructure_models.py
├── shared/                 # kernel compartido
│   ├── domain/             # Entity, AggregateRoot, DomainEvent, errores, roles, GeoPoint
│   ├── application/        # puerto UnitOfWork
│   ├── infrastructure/     # SQLAlchemy, unidad de trabajo, bus de eventos en memoria
│   ├── security/           # bcrypt y JWT
│   └── api/                # dependencias de auth/roles y manejo de errores
└── contexts/<contexto>/
    ├── domain/             # agregados, value objects, eventos, interfaces de repositorio
    ├── application/        # casos de uso y puertos hacia otros contextos
    ├── infrastructure/     # ORM, repositorios y adaptadores (anticorrupción)
    └── api/                # routers y esquemas Pydantic
migrations/                 # migraciones de Alembic (env.py y versions/)
```

Reglas que sigue el código:
- El dominio no importa FastAPI ni SQLAlchemy. Los modelos ORM viven en `infrastructure` y los repositorios traducen entre ORM y dominio.
- Un contexto nunca usa el modelo de otro directamente: pide lo que necesita mediante un puerto (`application/ports.py`) que se implementa con un adaptador en `infrastructure/adapters.py`.
- Cada caso de uso confirma una sola transacción. Después del commit, la unidad de trabajo publica los eventos del agregado y los manejadores de otros contextos reaccionan.
- Los errores de dominio se traducen a HTTP en un solo lugar: 401, 403, 404, 409 (regla de negocio o duplicado) y 422 (dato inválido), con cuerpo `{"error": ..., "detail": ...}`.

## Contextos

| Contexto | Agregados | Qué resuelve |
|---|---|---|
| `identity` | `User`, `PasswordReset` | Registro de estudiantes con correo institucional, inicio de sesión con JWT, recuperar la contraseña por correo, cuentas de conductor y administrador. |
| `transit` | `Stop`, `Route` | Paradas georreferenciadas y rutas con paradas ordenadas (mínimo dos para operar). |
| `fleet` | `Vehicle`, `Driver` | Buses con placa ecuatoriana, conductores con cédula validada, licencia vigente y disponibilidad. |
| `trips` | `Trip` (con `Reservation`), `WeeklySchedule`, `ScheduleSubscription` | Programación, reservas con cupo, abordaje (también sin reserva), inicio, fin y cancelación. |
| `tracking` | `PositionReport` | Posiciones GPS del celular del conductor o del sensor, historial, ETA a una parada y canal WebSocket en vivo. |
| `devices` | `Device` | Dispositivos IoT por bus con clave propia (guardada como hash) e ingesta de ubicación. |
| `riders` | `RiderProfile`, `TripReminder` | Perfil del estudiante: rutas favoritas, trayectos personales, rutas más usadas y recordatorios de viaje. |
| `notifications` | `Notification`, `PushDevice`, `MessageTemplate` | Bandeja de avisos (viaje asignado, reserva confirmada, bus en camino, bus por llegar, salida de la ruta favorita, avisos del conductor, viaje cancelado, viaje perdido, incidencias) y notificaciones push a los teléfonos con Expo. |
| `safety` | `Incident`, `TrustedContact`, `TripShare` | Incidencias del viaje (tráfico, falla mecánica, pasajero, accidente, clima) y alertas SOS que atiende la central de transporte. Centro de seguridad: contactos de confianza y enlace para compartir el viaje en vivo. |
| `inspections` | `PreTripCheck` | Chequeo previo del bus antes de cada viaje: sensores revisados solos y revisión visual del conductor. Sin un chequeo aprobado el viaje no inicia. |
| `monitoring` | `VehicleAlert`, `RiskZone` | Alertas automáticas de la flota: exceso de velocidad, GPS sin señal, batería baja y bus en zona de riesgo, que se cierran solas al normalizarse. |
| `ratings` | `TripRating` | Calificación de cada viaje (estrellas, destacados y comentario) y nota de los conductores. |
| `conduct` | `PassengerReport`, `Suspension`, `Appeal` | Reportes de pasajeros que hacen los conductores, revisión de Seguridad UCE (advertir, suspender o descartar), bloqueo de reservas durante la suspensión y apelaciones. |
| `support` | `SupportTicket`, `LostItemReport`, `FoundItem` | Ayuda y soporte: conversaciones de estudiantes y conductores con la central, respuestas del personal (administradores y Soporte), preguntas frecuentes con búsqueda y objetos perdidos. |
| `reports` | — (solo lectura) | Panel del administrador, reportes de viajes, puntualidad y satisfacción con descarga en CSV y PDF, y resumen del día del conductor. |

### Roles
- **STUDENT**: se registra solo, con correo `@uce.edu.ec`. Reserva, aborda, sigue el bus y gestiona su perfil.
- **DRIVER**: lo crea un administrador (`POST /users` y luego `POST /drivers`). Se conecta, inicia y termina sus viajes, envía su ubicación y registra abordajes.
- **ADMIN**: el primero se crea al arrancar con `BOOTSTRAP_ADMIN_EMAIL` y `BOOTSTRAP_ADMIN_PASSWORD`. Gestiona paradas, rutas, flota, viajes y dispositivos.
- **SUPPORT**: lo crea un administrador (`POST /users` con `role: SUPPORT`). Personal de la central que consulta todo (panel, cuentas, viajes, alertas, incidencias, reportes de pasajeros) pero no puede modificar nada. Las consultas del panel usan la dependencia `StaffReader` (administrador o Soporte).

### Reglas de negocio principales
- Nadie elige su rol al registrarse; el registro público siempre crea un estudiante.
- Un estudiante tiene como máximo una reserva activa a la vez y nunca se supera la capacidad del viaje.
- Cada reserva recibe el asiento libre con el número más bajo y un código de abordaje de 6 dígitos, únicos dentro del viaje.
- Un viaje solo se puede iniciar desde 60 minutos antes de su salida y solo lo inicia el conductor asignado.
- Un conductor o bus no puede tener dos viajes con menos de 45 minutos de diferencia.
- Un conductor con la licencia vencida no puede conectarse ni iniciar viajes.
- Al terminar un viaje, quien reservó y no abordó queda como `NO_SHOW` y recibe un aviso.
- Un viaje programado que no se inició 3 horas después de su salida se cierra solo: queda `CANCELLED` con el motivo "El viaje no inició a tiempo" y sus reservas pasan a `CANCELLED`, sin avisos. Una tarea en segundo plano lo revisa cada `STALE_TRIP_CHECK_INTERVAL_SECONDS` (300 por defecto; 0 la desactiva).
- El conductor no puede repetir el mismo aviso antes de 2 minutos. "Salida en 5 minutos" solo se envía antes de iniciar el viaje y "Llegué a la UCE" solo con el viaje en curso.
- Un estudiante solo puede enviar alertas SOS; los demás tipos de incidencia los reporta el conductor. Cada persona tiene como máximo un SOS activo.

## Tiempo real

`WS /api/v1/tracking/trips/{trip_id}/live?token=<JWT>`

El token va como parámetro porque los WebSocket de React Native no siempre permiten encabezados. Mensajes:
```json
{"type": "position", "data": {"trip_id": "...", "location": {"latitude": -0.2, "longitude": -78.5}, "speed_kmh": 30, ...}}
{"type": "trip_status", "data": {"trip_id": "...", "status": "IN_PROGRESS", "at": "..."}}
{"type": "bus_status", "data": {"trip_id": "...", "status": "FULL", "at": "..."}}
{"type": "announcement", "data": {"trip_id": "...", "kind": "DELAYED", "delay_minutes": 15, "reason": "...", "at": "..."}}
```
Al conectarse se envía la última posición conocida. El cliente puede mandar cualquier texto como ping.

## Notificaciones push

Cada aviso que se guarda en la bandeja se envía también como notificación push a los teléfonos del destinatario, usando el servicio de Expo (que entrega a Android y a iOS sin manejar credenciales de Google ni de Apple).

1. La app pide permiso, obtiene su token con `Notifications.getExpoPushTokenAsync()` y lo registra con `POST /notifications/me/devices` (`{"token": "...", "platform": "android" | "ios"}`). Conviene repetirlo cada vez que se abre la app, porque Expo puede cambiar el token; registrar el mismo token no lo duplica. La app guarda el `id` que devuelve.
2. Al cerrar sesión, la app llama a `DELETE /notifications/me/devices/{id}`. Si otra persona inicia sesión en el mismo teléfono, el token pasa a su cuenta.
3. Cuando se crea un aviso, el servidor envía la notificación en un hilo aparte, para no retrasar la respuesta. La notificación lleva en `data` el `trip_id` y el tipo de aviso (`kind`), para que la app abra la pantalla del viaje al tocarla.
4. Si Expo responde que el teléfono ya no está registrado (`DeviceNotRegistered`, la app se desinstaló), el token se borra.
5. **Recibos:** que Expo acepte la notificación no significa que llegó. Por eso se guarda el *ticket* de cada notificación aceptada (tabla `notifications_push_tickets`, migración 0022). Cada 15 minutos (`PUSH_RECEIPT_CHECK_INTERVAL_SECONDS`) se piden a Expo los recibos (`/push/getReceipts`) de los tickets con más de 15 minutos, como recomienda Expo:
   - `ok`: llegó y el ticket se borra.
   - `DeviceNotRegistered`: se borra el token de ese teléfono.
   - Otro error (`MessageTooBig`, `MessageRateExceeded`…): queda en el log.
   - Sin recibo: se vuelve a preguntar. A las 24 horas el ticket vence, porque Expo ya no guarda el recibo.
   - Si Expo no responde, no se toca ningún ticket.

Se activa con `PUSH_NOTIFICATIONS_ENABLED=true`. `EXPO_ACCESS_TOKEN` solo hace falta si en expo.dev se activa "Enhanced push security". Las pruebas no salen a internet: usan un servidor de Expo simulado.

## Reportes de pasajeros, suspensiones y apelaciones

Pantallas del prototipo que cubre: *Conductor/Reportar pasajero*, *Admin/Reportes de pasajeros* y *Estudiante/Cuenta suspendida*.

- **Conductor:** antes de decidir si un pasajero sube, `GET /conduct/trips/{trip_id}/passengers/{student_id}` muestra su nombre, ruta, asiento y reportes previos.
  - `POST /conduct/trips/{trip_id}/reports` lo reporta con un motivo: `DRUNK` (estado etílico), `AGGRESSION`, `HARASSMENT`, `DAMAGE` u `OTHER`. Con `OTHER` la nota es obligatoria.
  - `boarding_denied` indica si no lo dejó subir.
  - Solo puede reportar el conductor asignado al viaje, y solo a pasajeros con reserva en él. Hay un reporte por pasajero y viaje.
- **IA y privacidad:** la IA del celular solo sugiere un motivo. Al backend llegan la sugerencia y su confianza (`ai_suggestion`, `ai_confidence`); la imagen nunca se envía ni se guarda.
- **Seguridad UCE (administrador):** recibe el aviso "Nuevo reporte de pasajero".
  - `GET /conduct/overview` cuenta los reportes por revisar y las suspensiones activas.
  - `GET /conduct/reports?status_filter=PENDING` lista los reportes con textos listos ("Ana Pérez · Estado etílico", "IA: confianza media · primer reporte").
  - Cada reporte se revisa una sola vez: `/warn` advierte, `/suspend` suspende de 1 a 30 días (7 por defecto) y `/dismiss` descarta.
- **Ninguna suspensión es automática:** la decide una persona y se avisa al estudiante. Mientras dura, el estudiante ve rutas y horarios, pero `POST /trips/{id}/reservations` responde 409.
- **Estudiante:** `GET /conduct/me` muestra si está suspendido, hasta cuándo, por qué reporte y el estado de su apelación.
  - `POST /conduct/me/appeal` apela una sola vez por suspensión, con 20 a 1000 caracteres.
  - Seguridad recibe el aviso y la revisa en 48 horas como máximo (`review_due_at`).
  - `POST /conduct/appeals/{id}/resolve` acepta, lo que levanta la suspensión, o rechaza. El estudiante recibe la respuesta.

## Recordatorios de viaje

Pantalla del prototipo que cubre: *Estudiante/Programar recordatorio*.

- **Qué guarda:** el estudiante elige ruta, parada, sentido (`TO_UCE` para "Ida a la UCE", `FROM_UCE` para "Salida de la UCE") y la hora local a la que toma el bus. El aviso llega `lead_minutes` antes, 10 por defecto y entre 5 y 60.
- **Repetición:** con "Repetir cada semana" (`repeat_weekly`) avisa los días elegidos (`weekdays`, 0 = lunes; lunes a viernes por defecto). Sin repetir, avisa una sola vez, en la próxima ocasión, y se apaga.
- **Envío:** una tarea en segundo plano revisa los recordatorios cada `REMINDER_CHECK_INTERVAL_SECONDS` (60 por defecto) y envía el aviso "Tu bus sale pronto" (`kind: TRIP_REMINDER`) a la bandeja y por push. Nunca avisa dos veces el mismo día. Si el servidor estuvo apagado en el minuto exacto, avisa al volver, siempre que el bus todavía no haya pasado.
- **Endpoints:** `GET/POST /riders/me/reminders` y `PATCH/DELETE /riders/me/reminders/{id}`, hasta 10 por estudiante. `active: false` lo apaga sin borrarlo. La parada tiene que pertenecer a la ruta. La respuesta incluye un `summary` listo para la tarjeta, por ejemplo "Lunes a viernes · aviso 10 min antes".
- **Calificar el viaje:** al terminar un viaje, quienes lo hicieron completo reciben "¿Cómo estuvo tu viaje?" (`kind: RATE_TRIP`, con `trip_id`).

## Ayuda y soporte

Pantalla del prototipo que cubre: *Ayuda y soporte* (preguntas frecuentes y "Escribir a la central").

- **Preguntas frecuentes:** `GET /support/faq?q=...` busca por palabras sin importar tildes ("contrasena" encuentra "contraseña"). Las respuestas están en `support/domain/faq.py` porque describen reglas de la app.
- **Escribir a la central:**
  - Estudiantes y conductores abren una conversación con `POST /support/tickets`: tema (`TRIP`, `RESERVATION`, `ACCOUNT`, `APP`, `SUGGESTION` u `OTHER`), asunto, primer mensaje y, si aplica, el viaje.
  - Cada persona puede tener hasta 3 conversaciones abiertas a la vez; la cuarta da `409`.
  - Cada uno ve solo las suyas (`GET /support/tickets/me`); las ajenas dan `404`.
- **La central responde:**
  - Administradores y Soporte ven la bandeja con `GET /support/tickets`: primero lo que espera respuesta, con el nombre y rol de quien escribió. Se filtra por `status` y `category`.
  - Responder (`POST /support/tickets/{id}/messages`) deja la conversación en `ANSWERED` y avisa a quien escribió. Si esa persona vuelve a escribir, regresa a `OPEN`.
  - Este es el único lugar donde Soporte escribe: el resto del panel es de solo lectura para ese rol.
- **Sin leer:** al abrir una conversación (`GET /support/tickets/{id}`) se marcan como leídos los mensajes del otro lado. Las listas devuelven `unread` para quien consulta.
- **Cerrar:** la central o quien escribió la cierran con `POST .../close`; si la cierra la central, quien escribió recibe un aviso. Cerrada ya no recibe mensajes (`409`): se abre otra.
- **Avisos:** cada consulta nueva llega a los administradores (`SUPPORT_TICKET_OPENED`); cada respuesta y cada cierre, a quien escribió (`SUPPORT_REPLY`, `SUPPORT_CLOSED`).

## Zonas de riesgo

- **Zonas:** la central dibuja en el mapa un círculo con `POST /risk-zones`: nombre, centro, radio (50 a 5000 m), nivel (`LOW`, `MEDIUM`, `HIGH`) y descripción ("asaltos frecuentes en la noche").
  - Se editan con `PATCH /risk-zones/{id}` y se activan o desactivan con `PUT /risk-zones/{id}/status`.
  - Las ven el administrador, Soporte y los conductores (para su mapa). Los estudiantes no.
- **Alerta automática `RISK_ZONE`:** con cada posición de un bus en viaje se revisa si está dentro de una zona activa.
  - Al entrar se abre la alerta y la central recibe "Bus en zona de riesgo" con el nombre y el nivel.
  - Hay una sola alerta abierta por bus. Si pasa por zonas que se superponen, la alerta queda con la de mayor nivel (`value` = 1 bajo, 2 medio, 3 alto; `zone_id` dice cuál).
  - Se cierra sola cuando el bus se aleja **50 m más allá del borde**, para que no se abra y cierre sin parar en el límite. También la puede cerrar la central como cualquier alerta.
- **Migración 0021:** tabla `monitoring_risk_zones` y columna `zone_id` en `monitoring_vehicle_alerts`.

## Paradas cercanas y "Para ti"

- **Paradas cercanas:** `GET /stops/nearby?lat=..&lng=..&radius_m=800` devuelve las paradas activas dentro del radio, de la más cercana a la más lejana.
  - Cada una trae la distancia, los minutos caminando (a unos 80 m por minuto) y las rutas activas que pasan por ella.
  - Una parada por donde no pasa ninguna ruta no se muestra, porque no le sirve al estudiante.
  - El radio va de 50 a 3000 m.
- **Para ti:** `GET /riders/me/for-you` arma las tarjetas de la pantalla de inicio. Cada tarjeta es la próxima salida con asientos libres (en las próximas 12 horas) de una ruta que le puede servir, con el motivo:
  - `FAVOURITE`: "Tu ruta favorita «Casa»".
  - `FREQUENT`: "Viajas seguido en esta ruta (6 viajes)", desde dos viajes.
  - `NEARBY`: "Pasa por El Ejido, a 1 min de ti", solo si se envían `lat` y `lng`. Incluye la parada sugerida.
- **Reglas de "Para ti":**
  - Si una ruta cumple varios motivos, gana el primero de la lista.
  - Hay una tarjeta por ruta, ordenadas por hora de salida, con un máximo de 5.
  - Sin favoritas, historial ni ubicación, la lista viene vacía.

## Horarios semanales y suscripciones

- **Horario semanal:** la central define una salida que se repite con `POST /schedules`: ruta, conductor, bus, días (`0` = lunes … `6` = domingo), hora local y, si quiere, menos asientos que los del bus. Se validan la ruta, el conductor y la capacidad igual que al programar un viaje.
- **Viajes automáticos:**
  - Un proceso en segundo plano (`SCHEDULE_CHECK_INTERVAL_SECONDS`, 300 por defecto) crea los viajes de los próximos 7 días.
  - Crea uno solo por horario y día, gracias a la tabla `trips_schedule_runs`, aunque corra muchas veces.
  - Si un viaje choca con otro del mismo conductor o bus, se salta y queda en el log.
  - `POST /schedules/generate` lo hace al momento y devuelve los creados y los saltados con el motivo.
- **Suscripción:** el estudiante se suscribe con `PUT /schedules/{id}/subscription`, con su parada si quiere (tiene que ser de la ruta).
  - Como solo se permite una reserva activa por persona, no se aparta el asiento de toda la semana.
  - El mismo proceso reserva solo, **2 horas antes** de cada salida, a los suscritos que estén libres; llega el aviso normal de reserva.
  - Si no se puede (bus lleno, suspensión, otra reserva), el estudiante recibe `AUTO_RESERVE_FAILED` con el motivo.
  - Cada viaje se intenta una sola vez por suscrito; si ya había reservado por su cuenta, no se hace nada.
- **Desactivar:** `POST /schedules/{id}/deactivate` deja de crear viajes nuevos; los ya creados siguen y no acepta suscripciones nuevas.

## Objetos perdidos

Parte de la pantalla *Ayuda y soporte*.

- **El estudiante reporta** lo que perdió con `POST /support/lost-items`:
  - qué es (`PHONE`, `WALLET`, `BAG`, `DOCUMENTS`, `KEYS`, `CLOTHING`, `ELECTRONICS` u `OTHER`) y una descripción;
  - qué día lo perdió: hasta 30 días atrás, nunca una fecha futura;
  - si lo sabe, el viaje o la ruta.

  Ve sus reportes en `GET /support/lost-items/me` y puede cancelarlos ("ya no lo busco").
- **El conductor o la central registran** lo que encontraron en el bus con `POST /support/found-items`. Queda guardado (`STORED`) hasta que aparezca su dueño.
- **La central une ambos:**
  - `GET /support/lost-items/{id}/candidates` sugiere los objetos guardados de la misma categoría con hasta 3 días de diferencia. Primero aparecen los del mismo viaje y los más cercanos en fecha.
  - `POST .../match` aparta el objeto para el estudiante e indica dónde retirarlo; el estudiante recibe un aviso (`LOST_ITEM_FOUND`).
  - Un objeto apartado ya no se sugiere para otros reportes y no se puede unir a otro.
  - `POST .../returned` marca la entrega.
  - `POST .../close` termina la búsqueda si no apareció y avisa al estudiante (`LOST_ITEM_NOT_FOUND`).
- **Quién:** la central es administradores y Soporte; los conductores solo registran hallazgos.

## Plantillas de avisos

Pantallas del prototipo que cubre: *Admin/Plantillas* y *Editar plantilla*.

- **Qué se personaliza:** el texto de los avisos automáticos a los estudiantes: bus por llegar, salida del bus, salida de la ruta favorita, reserva confirmada, viaje cancelado, recordatorio de viaje y calificar el viaje. Las alertas de la central (SOS, incidencias, flota) no se editan.
- **Variables:** cada plantilla dice cuáles puede usar, con su descripción y un valor de ejemplo.
  - `{ruta}`, `{parada}`, `{minutos}`, `{hora}`, `{motivo}` y `{sentido}`, según el aviso.
  - Una variable que ese aviso no tiene se rechaza con `422` y el mensaje dice cuáles sirven.
  - `{bus}` todavía no existe: los avisos no conocen la placa del bus.
- **Borrador y publicación:**
  - `PUT /notifications/templates/{tipo}` guarda el borrador (título de hasta 65 caracteres y mensaje de hasta 180, para que se lean completos en la pantalla bloqueada).
  - Lo que se envía no cambia hasta `POST .../publish`; desde ese momento todos los avisos de ese tipo salen con el texto nuevo.
  - `POST .../unpublish` vuelve al texto de siempre y conserva el borrador.
  - Sin plantilla publicada se usa el texto de siempre, que está en `notifications/domain/templates.py`.
- **Probar antes de publicar:**
  - `POST .../preview` muestra cómo se ve un texto con valores de ejemplo, sin guardarlo (para la vista previa mientras se escribe).
  - `POST .../test` envía el borrador solo a quien lo prueba, a su bandeja y a su teléfono, con el título marcado "[Prueba]".
- **Quién:** Soporte puede ver las plantillas; solo el administrador las edita, prueba y publica.
- **Canal:** por ahora las plantillas son para la bandeja y las notificaciones push. Los avisos por correo quedan para cuando se envíen correos reales.

## Roles y registro de accesos

Pantalla del prototipo que cubre: *Admin/Roles y accesos*.

- **Roles:** `GET /security/roles` devuelve cada rol con sus cuentas activas, la lista de sus permisos y un resumen para la tarjeta ("1.180 usuarios · ver rutas, reservar, check-in").
  - Los permisos están en `identity/domain/permissions.py` y describen lo que la API ya aplica.
  - El administrador tiene todo lo de Soporte y además puede modificar.
- **Políticas activas:** duración del token de acceso, bloqueo tras 5 intentos y dominio de los estudiantes, leídos de la configuración ("JWT 15 min · bloqueo tras 5 intentos · solo @uce.edu.ec para estudiantes.").
- **Registro de accesos:** `GET /security/access-log` (solo administradores) lista, lo más reciente primero, cada uno de estos eventos:
  - inicio de sesión (`LOGIN_SUCCEEDED`);
  - contraseña incorrecta (`LOGIN_FAILED`);
  - bloqueo por intentos (`LOGIN_BLOCKED`);
  - cierre de sesión (`LOGOUT`);
  - reuso de un token de renovación ya canjeado (`SESSION_REUSE_DETECTED`, posible robo).
- **Datos guardados:** el correo, la cuenta, la IP de la conexión, el navegador o app (`User-Agent`) y la hora. Nunca guarda contraseñas ni tokens.
- **Filtros:** `user_id`, `email`, `event` y `limit` (hasta 500).
- **IP:** se toma de la conexión y no de `X-Forwarded-For`, porque cualquiera puede inventar ese encabezado. Detrás de un proxy hay que configurar uvicorn con `--proxy-headers`.

## Sesión y bloqueo de la cuenta

Cubre lo que pide el prototipo: sesiones de 15 minutos y bloqueo tras 5 intentos fallidos.

- **Sesión corta con renovación:** `POST /auth/login` entrega un token de acceso de 15 minutos (`ACCESS_TOKEN_EXPIRE_MINUTES`) y un `refresh_token` de 30 días (`REFRESH_TOKEN_EXPIRE_DAYS`). Antes de que venza el de acceso, la app llama a `POST /auth/refresh` y recibe un par nuevo, sin pedir la contraseña.
- **Rotación:** cada `refresh_token` sirve una sola vez. Si se vuelve a usar uno ya canjeado (señal de que alguien lo copió), se corta toda esa sesión, también para el dueño, que tendrá que iniciar sesión de nuevo.
- **Cerrar sesión:** `POST /auth/logout` corta solo la sesión de ese teléfono. Cambiar o restablecer la contraseña y desactivar la cuenta cortan todas las sesiones del usuario.
- **Bloqueo:** 5 contraseñas incorrectas seguidas para un correo, en 15 minutos, bloquean ese correo por 15 minutos, aunque luego se escriba la contraseña correcta. La respuesta es `429` con el encabezado `Retry-After`. Se cuenta por correo exista o no la cuenta, para no revelar cuáles están registradas. Un inicio de sesión correcto o restablecer la contraseña levantan el conteo.
- **Almacenamiento:** de cada `refresh_token` solo se guarda su hash. La app debe guardarlo en el almacenamiento seguro del teléfono (Keychain o Keystore, por ejemplo con `expo-secure-store`).

## Recuperar la contraseña

Pantalla del prototipo que cubre: *Auth/Recuperar contraseña* ("Te enviaremos un enlace seguro que vence en 15 minutos").

1. La app envía `POST /auth/password/forgot` con `{"email": "..."}`. La respuesta es siempre `202` con el mismo mensaje, para no revelar qué correos están registrados.
2. Si la cuenta existe y está activa, el backend envía en segundo plano un correo con el enlace `PASSWORD_RESET_URL?token=...` (por defecto `ucesaferide://restablecer-contrasena?token=...`), que abre la app en "Nueva contraseña". Como el envío ocurre después de responder, el tiempo de respuesta tampoco delata si la cuenta existe.
3. La app envía `POST /auth/password/reset` con `{"token": "...", "new_password": "..."}` y recibe `204`. Si el enlace venció, ya se usó o fue reemplazado por uno más nuevo, recibe `422`.

Reglas:
- El enlace vence en 15 minutos y sirve una sola vez.
- Pedir otro enlace anula los anteriores.
- Una cuenta recibe como máximo 3 enlaces cada 15 minutos; los pedidos de más se ignoran sin avisar.
- En la base solo se guarda la huella SHA-256 del token: quien lea la base no puede usar los enlaces pendientes.
- Las cuentas desactivadas no reciben enlace, y los enlaces que tenían pendientes dejan de servir.

El correo se envía por SMTP (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_STARTTLS`, `MAIL_FROM`). Sin `SMTP_HOST` no se envía nada: en desarrollo el enlace aparece en el log para probar el flujo, y en otros entornos solo se registra que no se envió. Para probar en local con un buzón real se puede usar Mailpit (`SMTP_HOST=localhost`, `SMTP_PORT=1025`, `SMTP_STARTTLS=false`).

## Boleto y abordaje con QR

Pantallas del prototipo que cubre: *Reserva confirmada*, *Conductor/Abordaje QR* y *Contingencia/Cámara denegada*.

1. Al reservar, el estudiante recibe:
   - El asiento libre con el número más bajo. Si el bus pierde asientos, quien tenía uno que ya no existe pasa a uno libre.
   - Un código aleatorio de 6 dígitos.
2. `GET /trips/{id}/ticket` devuelve el boleto: asiento, parada, `boarding_code` y `qr_payload` (`UCESR1:<id del viaje>:<código>`). La app dibuja ese texto como QR y muestra el código debajo.
3. El conductor valida con `POST /trips/{id}/board-by-code` (`{"code": "..."}`). Puede enviar el texto del QR escaneado o el código tecleado, si no hay cámara. La respuesta trae la reserva y el contador "10/30 a bordo".
   - `409` si el QR es de otro viaje o el estudiante ya está a bordo.
   - `404` si el código no es de una reserva activa del viaje (por ejemplo, una cancelada).
4. El código solo lo ve el estudiante: la lista de pasajeros del conductor muestra el asiento, pero no el código.

En la base, dos índices únicos parciales impiden repetir asiento o código entre las reservas activas de un viaje. La migración 0007 dio asiento y código a las reservas activas que ya existían.

## Avisos inteligentes

| Aviso (`kind`) | Cuándo | Quién lo recibe |
|---|---|---|
| `ROUTE_DEPARTED` | El conductor inicia el viaje | Quienes tienen la ruta en favoritas y no reservaron (los que reservaron reciben `TRIP_STARTED`) |
| `BUS_APPROACHING` | El GPS indica que el bus llega en 5 minutos o menos a la parada del estudiante | El estudiante con reserva que todavía no sube. Una sola vez por viaje |
| `DRIVER_ANNOUNCEMENT` | El conductor toca un aviso en "Estado y avisos" | Estudiantes con reserva (esperando o a bordo) y quienes siguen la ruta |

- **Bus por llegar**: cada posición GPS de un viaje en curso publica `PositionRecorded`. El contexto `tracking` calcula la llegada a la parada de cada estudiante que espera, con la misma fórmula de `GET /tracking/trips/{id}/eta`. La tabla `tracking_arrival_alerts` tiene un índice único por viaje y estudiante, así el aviso no se repite aunque lleguen varias posiciones a la vez.
- **Avisos del conductor**: `POST /trips/{id}/announcements` con `kind`:
  - `DEPARTING_SOON` ("Salida en 5 minutos").
  - `DELAYED`, con `delay_minutes` de 1 a 120 y `reason` opcional.
  - `ARRIVED_UCE` ("Llegué a la UCE").
  - `LAST_TRIP` ("Último viaje de la noche").
  
  El aviso también se difunde por el canal en vivo del viaje.
- **Estado del bus**: `PUT /trips/{id}/bus-status` con `DEPARTING`, `ON_ROUTE`, `ALMOST_FULL`, `FULL` o `AT_UCE`.
  - Antes de iniciar el viaje solo se puede marcar `DEPARTING`.
  - El estado aparece en el detalle del viaje (`bus_status`, `bus_status_at`) y se difunde por el canal en vivo.

## Calificaciones

Pantallas del prototipo que cubre: *Estudiante/Calificar viaje* y la nota en *Perfil del conductor*.

1. Cuando su viaje termina, el estudiante envía `POST /ratings/trips/{id}` con:
   - `stars`, de 1 a 5. La app muestra el texto bajo las estrellas: "Malo", "Regular", "Bueno", "Muy bueno" o "Excelente".
   - `highlights`, opcional, con lo que destaca: `PUNCTUAL`, `SAFE_DRIVING`, `FRIENDLY` o `CLEAN_BUS`.
   - `comment`, opcional, de hasta 280 caracteres para el conductor.
2. Solo puede calificar quien subió al bus y ya terminó su viaje: se bajó, o seguía a bordo cuando el conductor finalizó el viaje. Quien no se presentó no califica.
3. Cada estudiante califica un viaje una sola vez, y como máximo 7 días después de terminarlo. La base de datos impide guardar dos calificaciones del mismo estudiante para el mismo viaje, aunque lleguen a la vez.
4. `GET /ratings/trips/{id}/me` devuelve la calificación que ya dio, o `404` si todavía no calificó. La app lo usa para saber si debe mostrar la pantalla.
5. `GET /ratings/drivers/{driver_id}` devuelve la nota del conductor: promedio con un decimal, cantidad, calificaciones por estrella y cuántas veces destacaron cada cosa. `GET /ratings/drivers/me` devuelve lo mismo para el conductor que consulta.
6. Los comentarios (`recent`) solo los ven el propio conductor y los administradores, y nunca dicen qué estudiante los escribió.

## Panel y reportes del administrador

Pantallas del prototipo que cubre: *Admin/Panel* (Centro de control) y *Admin/Reportes*. El contexto `reports` no guarda nada: consulta las tablas de los demás contextos con `COUNT` y `AVG`, sin modificarlas.

- `GET /reports/dashboard` devuelve:
  - Viajes programados para hoy (sin los cancelados).
  - Buses en ruta y buses que pueden operar ("9/12").
  - Cuentas activas.
  - Incidencias y SOS sin cerrar, con la más reciente para la tarjeta roja.
- `GET /reports/summary?period=WEEK|MONTH` devuelve los últimos 7 o 30 días, contando hoy:
  - Viajes terminados por día, incluidos los días sin viajes, para el gráfico de barras.
  - Total de viajes y su variación frente al periodo anterior del mismo largo ("+12 %").
  - Puntualidad: porcentaje de viajes que arrancaron como máximo 5 minutos después de su hora programada.
  - Satisfacción: promedio de estrellas de las calificaciones del periodo.
  - Pasajeros transportados.
- `GET /reports/summary.csv?period=...` descarga el mismo reporte en CSV para abrirlo en Excel o Google Sheets.
- `GET /reports/summary.pdf?period=...` (administrador o Soporte) descarga el reporte en PDF (botón "Exportar PDF"), listo para imprimir o adjuntar: indicadores, gráfico de barras de viajes por día y tabla diaria. Los indicadores sin datos dicen "Sin datos" en lugar de un 0 engañoso. Se genera con `fpdf2`, en Python puro, sin dependencias del sistema.

Si no hay datos, un indicador vale `null` (por ejemplo, la puntualidad de una semana sin viajes) en lugar de mostrar un 0 % engañoso.

Los días se cuentan en hora de Ecuador continental (UTC−5, sin horario de verano). Un viaje de las 21:00 del lunes en Quito cuenta como del lunes, aunque en UTC ya sea martes. Todos los endpoints son solo para administradores.

## Resumen del día del conductor

Pantalla del prototipo que cubre: *Conductor/Resumen del día*.

- `GET /drivers/me/summary` devuelve la jornada de hoy (hora de Ecuador). Con `?day=AAAA-MM-DD` muestra días anteriores, hasta 31 días atrás.
- **Cifras:** viajes terminados, pasajeros que hicieron el viaje completo, kilómetros recorridos e incidencias reportadas en esos viajes.
- **Kilómetros:** se suman los tramos entre posiciones GPS seguidas de cada viaje. Un salto de más de 2 km entre dos posiciones es un error del GPS y no cuenta.
- **Turno:** "mañana", "tarde" o "noche" según la hora del primer viaje. Está "finalizado" cuando hubo viajes y no queda ninguno programado ni en curso. `shift_start` y `shift_end` son el primer arranque y el último fin.
- **Viajes del día:** cada uno con su hora de salida, pasajeros, hora de llegada y cuánto se adelantó o retrasó al salir, más un texto listo para la tarjeta ("28 pasajeros · llegó 06:55 (salió 2 min tarde)").
- **Cerrar turno:** es `PUT /drivers/me/availability` con `{"online": false}`.

## Incidencias y alertas SOS

Pantallas del prototipo que cubre: *Conductor/Reportar incidencia*, *Estudiante/Centro de seguridad*, *Estudiante/Alerta SOS enviada* y *Admin/Alertas*.

1. El conductor o el estudiante envía `POST /safety/incidents` con `kind` (`SOS`, `TRAFFIC`, `MECHANICAL`, `PASSENGER`, `ACCIDENT`, `WEATHER`), `description` (obligatoria salvo en SOS) y `location` (opcional).
2. El backend deduce el viaje: para el conductor, su viaje en curso; para el estudiante, el viaje donde tiene la reserva activa. Guarda el viaje, la ruta y el bus de ese momento. La app no envía el id del viaje, así nadie reporta sobre un bus en el que no va.
3. Si el teléfono no manda ubicación (permiso denegado), se usa la última posición GPS del bus.
4. Si la persona pulsa SOS otra vez con una alerta activa, se devuelve la misma (`200`) en lugar de crear otra (`201`).
5. Todos los administradores activos reciben un aviso en la bandeja y por push (`kind: SAFETY_ALERT`, con `incident_id` y `trip_id` en `data`).
6. La central atiende (`POST /safety/incidents/{id}/acknowledge`) y cierra con una nota (`POST /safety/incidents/{id}/resolve`). Quien reportó recibe un aviso en cada paso (`kind: INCIDENT_UPDATE`).
7. Quien reportó puede anularla con `POST /safety/incidents/{id}/cancel` ("Estoy bien · cancelar alerta"). La central recibe el aviso.

Estados: `OPEN` → `ACKNOWLEDGED` → `RESOLVED`, o `CANCELLED` desde los dos primeros. El panel (`GET /safety/incidents`) muestra primero los SOS activos y filtra por `status`, `kind` y `trip_id`.

## Centro de seguridad

Pantallas del prototipo que cubre: *Estudiante/Centro de seguridad* y el aviso *Viaje compartido con tus contactos*.

- **Pantalla:** `GET /safety/center` devuelve el bus que hay que verificar antes de subir (placa, modelo, conductor y ruta), el enlace vigente, cuántos contactos hay, cuántos reciben avisos automáticos y el teléfono de la central (`CENTRAL_PHONE`).
- **Contactos de confianza:** `GET/POST /safety/contacts` y `PATCH/DELETE /safety/contacts/{id}`, hasta 5 por estudiante. El celular se valida como número de Ecuador y se guarda como `+5939XXXXXXXX`; no se puede repetir. `notify_on_sos` indica si el contacto recibe el aviso automático con un SOS.
- **Compartir viaje en vivo:** `POST /safety/trips/{trip_id}/share` crea un enlace (`TRIP_SHARE_URL/<token>`) y, con `notify_contacts`, lo envía a los contactos. Se puede compartir solo un viaje con reserva activa del estudiante. Un enlace nuevo reemplaza al anterior y `DELETE /safety/trips/{trip_id}/share` lo corta.
- **Lo que ve la familia:** `GET /safety/shared/{token}` funciona sin cuenta. Muestra el primer nombre del estudiante, si ya subió, el bus, el conductor, la ruta y la última posición. Cuando el viaje termina deja de mostrar la posición.
- **Privacidad del enlace:** vale como máximo 4 horas y solo se guarda el hash del token. Un enlace inválido, vencido o cortado responde siempre `404`, sin dar pistas.
- **SOS:** cuando un estudiante envía un SOS, el sistema comparte su viaje solo y escribe a los contactos con `notify_on_sos`, con el enlace para seguir el bus.
- **Mensajes:** al ser un proyecto académico, los mensajes a los contactos no se envían por SMS ni WhatsApp: quedan en el log del servidor, con el celular enmascarado. El texto completo solo se muestra en desarrollo. Para producción basta con otra clase con el método `send(phone, text)`.

## Chequeo previo del bus

Pantalla del prototipo que cubre: *Conductor/Chequeo previo* ("4 de 5 listos").

1. Al abrir la pantalla, la app pide `GET /inspections/trips/{trip_id}`. Recibe el estado de cada sensor en ese momento, el último chequeo del viaje y los contadores `ready`/`total`.
2. El conductor revisa frenos, luces y llantas y envía `POST /inspections/trips/{trip_id}` con `{"brakes_ok", "lights_ok", "tires_ok", "note"}`.
3. Para "Desliza para iniciar viaje", `POST /trips/{id}/start` exige que el último chequeo del viaje esté **aprobado** y tenga **menos de 60 minutos**. Si no, responde `409` y explica el motivo.

| Elemento | Cómo se revisa | Si falla |
|---|---|---|
| GPS, cámara de cabina, sensor de velocidad, conectividad 4G | Solos: el sensor está `OK` si su equipo IoT dio señal en los últimos 10 minutos. Si el bus no tiene ese equipo, queda `NOT_INSTALLED`. | Queda como advertencia (`warnings`) y **no** impide salir: el celular del conductor también envía la posición. |
| Revisión visual (frenos, luces y llantas) | La confirma el conductor | El chequeo queda `REJECTED`, el viaje no puede iniciar y la central recibe el aviso "Bus no apto para salir" (`kind: PRE_TRIP_CHECK_FAILED`). |

- **Se puede repetir:** después de cambiar una luz, el conductor repite el chequeo y cuenta el último. Todos quedan guardados con la foto de los sensores de ese momento.
- **Quién lo hace:** solo el conductor asignado al viaje, y solo con el viaje programado. La central ve el estado de cada viaje y el historial en `GET /inspections?vehicle_id=&result=REJECTED`.
- **Señal de los equipos:** los equipos que no envían posición (cámara, sensor de velocidad, gateway 4G) avisan que siguen conectados con `POST /devices/telemetry/heartbeat` y el encabezado `X-Device-Key`. El GPS se da por conectado con cada posición que envía.

## Alertas automáticas de la flota

Pantalla del prototipo que cubre: *Admin/Alertas* (Monitoreo 24/7). Nadie las reporta: el sistema las detecta con los datos que envía cada bus.

| Alerta (`kind`) | Se abre | Se cierra sola |
|---|---|---|
| `SPEEDING` | Una posición del viaje trae más de 50 km/h (límite urbano) | Cuando el bus baja a 45 km/h o menos |
| `GPS_LOST` | Un bus en viaje lleva 5 minutos sin enviar posición (o sin enviar ninguna desde que arrancó) | Cuando llega una posición nueva o el viaje termina |
| `LOW_BATTERY` | La posición informa menos de 20 % de batería (`battery_pct`) | Cuando la batería vuelve a 30 % o más |

- **Una alerta por problema:** hay como máximo una alerta abierta por bus y tipo. Mientras dura el problema se actualiza la misma alerta con el peor valor (la velocidad máxima, la batería mínima, los minutos sin señal), y la base de datos lo garantiza con un índice único parcial.
- **Margen de cierre:** se cierra con margen (45 km/h, 30 %) para que un valor que oscila alrededor del límite no abra y cierre alertas sin parar.
- **Aviso a la central:** cada alerta nueva llega a la bandeja y al teléfono de los administradores (`kind: VEHICLE_ALERT`), una sola vez por alerta.
- **Revisión del GPS:** los buses sin señal se buscan en segundo plano cada `GPS_WATCHDOG_INTERVAL_SECONDS` (60 por defecto; 0 lo desactiva). Las otras dos alertas se revisan con cada posición que llega.
- **Batería:** `battery_pct` (0 a 100) es opcional en `POST /tracking/trips/{id}/positions` y en `POST /devices/telemetry/location`. Lo puede enviar el sensor GPS o el celular del conductor.
- **Endpoints (solo administradores):** `GET /monitoring/alerts?status=OPEN|RESOLVED&kind=&vehicle_id=` para las pestañas *Abiertas* y *Resueltas*, `GET /monitoring/alerts/{id}` y `POST /monitoring/alerts/{id}/resolve` con una nota opcional. Una alerta cerrada sola muestra `resolved_automatically: true` ("Resuelta automáticamente").

## IoT

1. El administrador registra el dispositivo con `POST /api/v1/devices` y recibe su `api_key` **una sola vez**.
2. El dispositivo envía `POST /api/v1/devices/telemetry/location` con el encabezado `X-Device-Key`.
3. Si el bus tiene un viaje en curso, la posición se asocia a ese viaje y se difunde por WebSocket.
4. Los equipos que no envían posición mandan cada pocos minutos `POST /api/v1/devices/telemetry/heartbeat` (también con `X-Device-Key`). El chequeo previo usa esa señal para saber qué sensores están conectados.

El modelo ya distingue tipos de dispositivo (GPS, cámara, sensor de velocidad) para cuando se agreguen esos datos.

## Endpoints (`/api/v1`)

| Área | Endpoints |
|---|---|
| Ayuda y soporte | `GET /support/faq` (público), `POST /support/tickets`, `GET /support/tickets/me` (estudiante y conductor), `GET /support/tickets` (admin y Soporte), `GET /support/tickets/{id}`, `POST /support/tickets/{id}/messages`, `POST /support/tickets/{id}/close` (quien escribió y la central) |
| Objetos perdidos | `POST /support/lost-items`, `GET /support/lost-items/me`, `POST /support/lost-items/{id}/cancel` (estudiante), `POST /support/found-items` (conductor, admin y Soporte), `GET /support/lost-items`, `GET /support/found-items`, `GET /support/lost-items/{id}/candidates`, `POST /support/lost-items/{id}/match`, `POST .../returned`, `POST .../close` (admin y Soporte) |
| Plantillas de avisos | `GET /notifications/templates`, `GET /notifications/templates/{tipo}`, `POST /notifications/templates/{tipo}/preview` (admin y Soporte), `PUT /notifications/templates/{tipo}`, `POST .../test`, `POST .../publish`, `POST .../unpublish` (admin) |
| Roles y accesos | `GET /security/roles` (admin y Soporte), `GET /security/access-log` (admin) |
| Auth | `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me`, `POST /auth/me/password`, `POST /auth/password/forgot`, `POST /auth/password/reset` |
| Usuarios (admin) | `GET/POST /users`, `GET /users/{id}`, `PATCH /users/{id}/status` |
| Paradas | `GET/POST /stops`, `GET /stops/nearby?lat=..&lng=..`, `GET/PATCH/DELETE /stops/{id}` |
| Rutas | `GET/POST /routes`, `GET/PATCH /routes/{id}`, `PATCH /routes/{id}/status` |
| Vehículos | `GET/POST /vehicles`, `GET/PATCH /vehicles/{id}`, `PATCH /vehicles/{id}/status` |
| Conductores | `GET/PATCH /drivers/me`, `PUT /drivers/me/availability`, `GET /drivers/me/summary`, `GET/POST /drivers`, `GET/PATCH /drivers/{id}` |
| Horarios semanales | `POST /schedules`, `POST /schedules/generate`, `POST /schedules/{id}/deactivate` (admin), `GET /schedules` (todos; el personal ve también los desactivados), `GET /schedules/me`, `PUT /schedules/{id}/subscription`, `DELETE /schedules/{id}/subscription` (estudiante) |
| Viajes | `POST/GET /trips`, `GET /trips/upcoming`, `GET /trips/me/student`, `GET /trips/me/driver`, `GET /trips/{id}`, `POST/DELETE /trips/{id}/reservations[/me]`, `POST /trips/{id}/board`, `/alight`, `/start`, `/complete`, `/cancel`, `POST /trips/{id}/passengers/{student_id}/board`, `/alight`, `PUT /trips/{id}/bus-status`, `POST /trips/{id}/announcements`, `GET /trips/{id}/ticket`, `POST /trips/{id}/board-by-code` |
| Rastreo | `POST /tracking/trips/{id}/positions`, `GET /tracking/trips/{id}/position`, `/history`, `/eta?stop_id=`, `GET /tracking/vehicles/{id}/position`, `WS /tracking/trips/{id}/live` |
| Dispositivos | `GET/POST /devices`, `PUT /devices/{id}/vehicle`, `PATCH /devices/{id}/status`, `POST /devices/{id}/rotate-key`, `POST /devices/telemetry/location`, `POST /devices/telemetry/heartbeat` |
| Perfil del estudiante | `GET /riders/me/for-you`, `GET/PATCH /riders/me`, `GET/POST /riders/me/favourites`, `DELETE /riders/me/favourites/{route_id}`, `GET/POST /riders/me/custom-routes`, `PATCH/DELETE /riders/me/custom-routes/{id}`, `GET /riders/me/usage`, `GET/POST /riders/me/reminders`, `PATCH/DELETE /riders/me/reminders/{id}` |
| Avisos | `GET /notifications/me`, `POST /notifications/me/read-all`, `POST /notifications/{id}/read`, `POST/GET /notifications/me/devices`, `DELETE /notifications/me/devices/{id}` |
| Calificaciones | `POST /ratings/trips/{id}`, `GET /ratings/trips/{id}/me`, `GET /ratings/drivers/me` (conductor), `GET /ratings/drivers/{driver_id}` |
| Chequeo previo | `GET /inspections/trips/{trip_id}`, `POST /inspections/trips/{trip_id}` (conductor), `GET /inspections` (admin) |
| Zonas de riesgo | `GET /risk-zones`, `GET /risk-zones/{id}` (admin, soporte, conductor), `POST /risk-zones`, `PATCH /risk-zones/{id}`, `PUT /risk-zones/{id}/status` (admin) |
| Alertas de la flota (admin) | `GET /monitoring/alerts`, `GET /monitoring/alerts/{id}`, `POST /monitoring/alerts/{id}/resolve` |
| Centro de seguridad (estudiante) | `GET /safety/center`, `GET/POST /safety/contacts`, `PATCH/DELETE /safety/contacts/{id}`, `POST/DELETE /safety/trips/{trip_id}/share`, `GET /safety/shared/{token}` (público) |
| Conducta | `GET /conduct/trips/{trip_id}/passengers/{student_id}`, `POST /conduct/trips/{trip_id}/reports` (conductor), `GET /conduct/overview`, `GET /conduct/reports`, `POST /conduct/reports/{id}/warn`, `/suspend`, `/dismiss`, `GET /conduct/appeals`, `POST /conduct/appeals/{id}/resolve` (admin), `GET /conduct/me`, `POST /conduct/me/appeal` (estudiante) |
| Seguridad | `POST /safety/incidents`, `GET /safety/incidents/me`, `POST /safety/incidents/{id}/cancel`, `GET /safety/incidents` (admin), `GET /safety/incidents/{id}`, `POST /safety/incidents/{id}/acknowledge`, `/resolve` (admin) |

## Qué cambió respecto al backend original (`uce-safe-ride`, rama `qa`)

| Original | Ahora | Por qué |
|---|---|---|
| 14 microservicios con Kafka, RabbitMQ, MQTT y MongoDB | Un monolito modular con 15 contextos y un bus de eventos en proceso | Mucho menos que desplegar y depurar para el tamaño actual; los límites entre contextos se mantienen. |
| El registro aceptaba `role` desde el cliente | El registro público siempre crea `STUDENT` y exige correo institucional | Cualquiera podía crearse una cuenta de administrador. |
| Iniciar un viaje no validaba su estado | Máquina de estados en el agregado `Trip` | Evita viajes iniciados dos veces o tras cancelarse. |
| Contadores de pasajeros duplicados en dos servicios | El cupo se calcula desde las reservas del propio `Trip` | Los contadores se desincronizaban. |
| Endpoints con `"driver-001"` y `"bus-101"` fijos | Conductor y bus salen del token y del viaje | Los valores fijos rompían el flujo real. |
| `python-jose` y `passlib` | `PyJWT` y `bcrypt` | Las dos librerías anteriores ya no se mantienen. |
| WebSocket que enviaba todo a todos | Un canal por viaje con token | Cada estudiante recibe solo su bus. |

## Pendiente

- **Pagos**: fuera de este alcance hasta definirlo con el profesor; el contexto `trips` no guarda tarifas.
- **Notificaciones push en la app móvil**: el backend ya guarda los tokens y envía; falta que la app pida el permiso y registre su token.
- **Varias réplicas de la API**: el canal en vivo funciona en un solo proceso; para escalar se cambia por Redis Pub/Sub o MQTT con la misma interfaz.
- **Revocación inmediata del token de acceso**: el token de acceso no tiene estado, pero cada petición revisa que la cuenta siga activa. Un cambio de contraseña corta las renovaciones al instante, aunque el token de acceso que ya se había entregado sirve hasta que vence (como máximo 15 minutos).
- **Datos de cámaras y sensores de puerta**: los tipos de dispositivo ya existen, falta la ingesta de esos datos. Con ella se agregan las alertas "puerta abierta en marcha" y "cámara desconectada" de *Admin/Alertas*. La velocidad y la batería ya llegan con la posición GPS.
- **Incidencias**: falta adjuntar foto y el clip de 30 s de la cámara del bus (necesita almacenamiento de archivos). Los mensajes a los contactos de confianza quedan en el log hasta contratar un proveedor de SMS o WhatsApp. La llamada al 911 la hace el teléfono, no el backend.
