# Guía de la API para la app móvil

Lo necesario para conectar la app con el backend. El detalle de cada endpoint (campos, tipos, ejemplos) está en la documentación interactiva: `http://<servidor>:8000/docs`. Las reglas de negocio están en el [README del backend](README.md).

## 1. Levantar el backend para probar la app

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0
python -m scripts.seed_demo --base-url http://localhost:8000
```

- `--host 0.0.0.0` deja entrar al teléfono. En la app, la URL base es la IP de la computadora en la red Wi-Fi (por ejemplo `http://192.168.1.20:8000/api/v1`), no `localhost`: en el teléfono, `localhost` es el propio teléfono.
- `seed_demo` crea las cuentas de prueba, todas con la contraseña `SafeRideDemo2026`:
  - Estudiantes: `estudiante1@uce.edu.ec`, `estudiante2@uce.edu.ec`, `estudiante3@uce.edu.ec`
  - Conductores: `conductor1@uce.edu.ec`, `conductor2@uce.edu.ec`
- Para ver un bus moviéndose en el mapa, usa el [simulador de GPS](README.md#simulador-de-gps).

Todas las rutas de esta guía van después de `/api/v1`.

## 2. Sesión

### Iniciar sesión

`POST /auth/login` con `{"email": "...", "password": "..."}` responde:

```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 900,
  "refresh_token": "Xk2...",
  "refresh_expires_in": 2592000,
  "user": {"id": "...", "email": "...", "full_name": "...", "role": "STUDENT", "is_active": true, "created_at": "..."}
}
```

- `user.role` dice qué pantallas mostrar: `STUDENT`, `DRIVER`, `ADMIN` o `SUPPORT`.
- Cada petición lleva el encabezado `Authorization: Bearer <access_token>`.
- Guarda el `refresh_token` en `expo-secure-store`, nunca en `AsyncStorage`. El `access_token` puede quedar en memoria.

### Renovar

El `access_token` dura 15 minutos (`expires_in`, en segundos). Para no pedir la contraseña otra vez:

1. Un poco antes de que venza, o al recibir un `401`, llama a `POST /auth/refresh` con `{"refresh_token": "..."}`.
2. La respuesta trae un par **nuevo** (mismo formato que el login). Guarda el `refresh_token` nuevo: el anterior ya no sirve.
3. Repite la petición que falló con el token nuevo.

Cuidado con renovar dos veces a la vez: si dos peticiones reciben `401` al mismo tiempo y las dos canjean el mismo `refresh_token`, el backend lo toma como un token robado y cierra la sesión. El cliente debe hacer **una sola** renovación y que las demás peticiones esperen su resultado:

```ts
let refreshing: Promise<string> | null = null;

async function getFreshAccessToken(): Promise<string> {
  if (!refreshing) {
    refreshing = refreshSession().finally(() => {
      refreshing = null;
    });
  }
  return refreshing;
}
```

Si `/auth/refresh` responde `401`, la sesión terminó (venció, se cambió la contraseña o se desactivó la cuenta): borra los tokens y lleva al login.

### Cerrar sesión

`POST /auth/logout` con `{"refresh_token": "..."}` (responde `204`). Antes, si la app registró su token de notificaciones push, llama a `DELETE /notifications/me/devices/{id}`.

## 3. Errores

Los errores del negocio llegan siempre así:

```json
{"error": "business_rule_violation", "detail": "Ya tienes una reserva activa en otro viaje"}
```

`detail` ya está en español y se puede mostrar tal cual al usuario. `error` sirve para decidir qué hacer:

| Código | `error` | Qué hacer en la app |
|---|---|---|
| `401` | `authentication_failed` | Renovar la sesión (sección 2). Si falla, ir al login. En `/auth/login` significa correo o contraseña incorrectos. |
| `403` | `permission_denied` | El rol no puede hacer eso. Normalmente es un error de la app: no mostrar esa opción a ese rol. |
| `404` | `not_found` | El recurso no existe o ya no está disponible (por ejemplo, un viaje cancelado o un código de boleto que no es de una reserva activa). |
| `409` | `business_rule_violation`, `already_exists` o `concurrent_write_conflict` | La acción choca con una regla. Mostrar `detail` y refrescar la pantalla: algo cambió en el servidor. |
| `422` | `invalid_value` | Un dato no es válido (correo que no es `@uce.edu.ec`, enlace de recuperación vencido, etc.). Mostrar `detail` junto al formulario. |
| `429` | `too_many_attempts` | Demasiados intentos de inicio de sesión. El encabezado `Retry-After` dice cuántos segundos esperar. |

Algunos `409` frecuentes, para preparar el texto de cada pantalla:

- Reservar: "Ya tienes una reserva activa en otro viaje", "Ya tienes un puesto en este viaje", "El bus está lleno", "Tu cuenta está suspendida hasta el ...".
- Iniciar el viaje (conductor): "Todavía es muy pronto para iniciar este viaje", "Haz el chequeo previo del bus antes de iniciar el viaje", "El chequeo previo venció (...): repítelo".
- Validar un boleto (conductor): "Este boleto es de otro viaje", "El estudiante ya está a bordo".
- Avisos del conductor: "Ya enviaste este aviso hace un momento".
- Cualquier acción sobre un viaje en un estado que no la permite: "No se puede ...: el viaje está CANCELLED".

**Excepción:** cuando el cuerpo de la petición no cumple el formato (falta un campo, un texto es muy corto), FastAPI responde `422` con otra forma:

```json
{"detail": [{"loc": ["body", "password"], "msg": "String should have at least 8 characters", "type": "string_too_short"}]}
```

Ahí `detail` es una lista y viene en inglés: conviene validar los formularios en la app antes de enviarlos, para que esto casi no ocurra. Para distinguir los dos casos, revisa si `detail` es texto o lista.

## 4. Flujos por rol

### Estudiante

1. **Registro:** `POST /auth/register` con `email` (`@uce.edu.ec`), `full_name` y `password` (8 a 72 caracteres). Luego, login.
2. **Inicio:** `GET /riders/me/for-you?lat=..&lng=..` (tarjetas "Para ti" con el motivo de cada sugerencia), `GET /stops/nearby?lat=..&lng=..` (paradas cercanas con minutos caminando), `GET /trips/upcoming` (viajes que se pueden reservar), `GET /riders/me/favourites`, `GET /notifications/me`.
3. **Reservar:** `POST /trips/{id}/reservations` con `{"stop_id": "..."}` (parada donde sube; opcional).
4. **Boleto:** `GET /trips/{id}/ticket` devuelve el asiento, el `boarding_code` y el `qr_payload`, que la app dibuja como QR.
5. **Seguir el bus:** abre el canal en vivo (sección 5). `GET /tracking/trips/{id}/eta?stop_id=...` da el tiempo estimado a su parada.
6. **Bajarse:** `POST /trips/{id}/alight`. Para cancelar la reserva antes de subir: `DELETE /trips/{id}/reservations/me`.
7. **Calificar:** `POST /ratings/trips/{id}` cuando el viaje terminó.
8. **Mis viajes:** `GET /trips/me/student`.
9. **Ayuda:** `GET /support/faq?q=...` para las preguntas frecuentes. Para escribir a la central, `POST /support/tickets` con `category`, `subject` y `message`; la respuesta llega como aviso `SUPPORT_REPLY` con el `ticket_id`, y la conversación se lee con `GET /support/tickets/{id}`.
10. **Horarios semanales:** `GET /schedules` lista las salidas que se repiten. `PUT /schedules/{id}/subscription` con `{"stop_id": "..."}` suscribe al estudiante: su asiento se reserva solo 2 horas antes de cada salida (llega `SEAT_RESERVED`, o `AUTO_RESERVE_FAILED` con el motivo). `GET /schedules/me` muestra sus suscripciones.
11. **Objetos perdidos:** `POST /support/lost-items` con `category`, `description` y `lost_on`. Si aparece, llega el aviso `LOST_ITEM_FOUND` con el lugar de retiro, que también se ve en `GET /support/lost-items/me`.

### Conductor

1. **Login** y `GET /drivers/me` (perfil, licencia, bus).
2. **Conectarse:** `PUT /drivers/me/availability` con `{"online": true}`.
3. **Sus viajes:** `GET /trips/me/driver`.
4. **Chequeo previo:** `GET /inspections/trips/{id}` y luego `POST /inspections/trips/{id}`. Sin un chequeo aprobado el viaje no inicia.
5. **Iniciar:** `POST /trips/{id}/start` (desde 60 minutos antes de la salida).
6. **Ubicación:** mientras el viaje está en curso, `POST /tracking/trips/{id}/positions` cada pocos segundos con `{"location": {"latitude": ..., "longitude": ...}, "speed_kmh": ..., "heading": ...}`. Si el bus tiene GPS propio, este paso no hace falta.
7. **Abordaje:** `POST /trips/{id}/board-by-code` con `{"code": "..."}`, que acepta el texto del QR escaneado o los 6 dígitos tecleados.
8. **Estado y avisos:** `PUT /trips/{id}/bus-status` (`DEPARTING`, `ON_ROUTE`, `ALMOST_FULL`, `FULL`, `AT_UCE`) y `POST /trips/{id}/announcements` (`DEPARTING_SOON`, `DELAYED` con `delay_minutes`, `ARRIVED_UCE`).
9. **Terminar:** `POST /trips/{id}/complete`.
10. **Resumen del día:** `GET /drivers/me/summary`.
11. **Ayuda:** igual que el estudiante, `POST /support/tickets` para escribir a la central.
12. **Zonas de riesgo:** `GET /risk-zones` devuelve los círculos activos (centro, radio, nivel y descripción) para pintarlos en el mapa del conductor.
13. **Objeto olvidado en el bus:** `POST /support/found-items` con `category`, `description` y, si lo sabe, `trip_id`.

## 5. Canal en vivo (WebSocket)

`ws://<servidor>:8000/api/v1/tracking/trips/{trip_id}/live?token=<access_token>`

- El token va en la URL porque el WebSocket de React Native no siempre deja poner encabezados.
- Si el token no es válido o la cuenta está desactivada, el servidor cierra con el código `1008`: renueva la sesión y vuelve a conectar.
- Al conectarse llega la última posición conocida; después, cada cambio. Tipos de mensaje: `position`, `trip_status`, `bus_status` y `announcement` (formato en el [README](README.md#tiempo-real)).
- Para que la conexión no se cierre por inactividad, envía cualquier texto cada 20 o 30 segundos.

```ts
type LiveMessage =
  | { type: "position"; data: { trip_id: string; location: { latitude: number; longitude: number }; speed_kmh: number | null } }
  | { type: "trip_status"; data: { trip_id: string; status: string; at: string } }
  | { type: "bus_status"; data: { trip_id: string; status: string; at: string } }
  | { type: "announcement"; data: { trip_id: string; kind: string; delay_minutes?: number; reason?: string; at: string } };

export function followTrip(
  baseWsUrl: string,
  tripId: string,
  getToken: () => Promise<string>,
  onMessage: (msg: LiveMessage) => void,
): () => void {
  let socket: WebSocket | null = null;
  let ping: ReturnType<typeof setInterval> | undefined;
  let retry: ReturnType<typeof setTimeout> | undefined;
  let attempts = 0;
  let stopped = false;

  async function connect() {
    const token = await getToken(); // renueva si hace falta (sección 2)
    if (stopped) return;
    socket = new WebSocket(`${baseWsUrl}/tracking/trips/${tripId}/live?token=${encodeURIComponent(token)}`);
    socket.onopen = () => {
      attempts = 0;
      ping = setInterval(() => socket?.send("ping"), 25_000);
    };
    socket.onmessage = (event) => onMessage(JSON.parse(event.data));
    socket.onclose = () => {
      clearInterval(ping);
      if (stopped) return;
      // Reintenta con espera creciente: 1 s, 2 s, 4 s... hasta 30 s.
      const delay = Math.min(30_000, 1_000 * 2 ** attempts++);
      retry = setTimeout(connect, delay);
    };
  }

  connect();
  return () => {
    stopped = true;
    clearTimeout(retry);
    clearInterval(ping);
    socket?.close();
  };
}
```

Si el usuario sale de la pantalla del mapa, llama a la función que devuelve `followTrip` para cerrar el canal.

## 6. Notificaciones push

Los pasos para registrar el teléfono están en el [README](README.md#notificaciones-push). La notificación trae en `data` el `trip_id` y el `kind`, para abrir la pantalla del viaje al tocarla.

## 7. Fechas

- El backend responde las fechas en ISO 8601 con zona horaria. Para mostrarlas, conviértelas a la hora local del teléfono.
- Al enviar una fecha, incluye siempre la zona: `2026-12-21T07:00:00-05:00`. En los filtros, una fecha sin zona se toma como UTC (cinco horas de diferencia con Quito), y al programar un viaje se rechaza con `422`.
