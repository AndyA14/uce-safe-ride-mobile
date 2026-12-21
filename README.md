# UCE Safe Ride

Plataforma de movilidad segura para la comunidad de la Universidad Central del Ecuador (UCE). Combina una **app móvil**, un **backend con Domain-Driven Design** y **dispositivos IoT** instalados en las unidades de transporte para ofrecer rastreo en tiempo real, gestión de flota y viajes seguros para estudiantes, docentes y personal.

## Componentes

| Carpeta | Tecnología | Descripción |
|---|---|---|
| `mobile/` | React Native + Expo + TypeScript | App para pasajeros y conductores: rutas, paradas, ubicación en vivo del bus, viajes y alertas. |
| `backend/` | Python + FastAPI (DDD) | API organizada en *bounded contexts* independientes. |
| IoT | GPS / sensores en las unidades | Envían telemetría (posición, velocidad, estado) al contexto `devices` / `tracking`. |

## Bounded contexts del backend

| Contexto | Responsabilidad |
|---|---|
| `identity` | Usuarios, autenticación y roles (estudiante, conductor, administrador y Soporte, que consulta el panel y responde las consultas de ayuda). |
| `fleet` | Vehículos, conductores y asignaciones. |
| `transit` | Rutas, paradas y horarios. |
| `riders` | Perfil del pasajero y preferencias. |
| `trips` | Ciclo de vida de los viajes (programación, reservas, abordaje, finalización). |
| `tracking` | Posiciones en tiempo real y ETA. |
| `devices` | Registro de dispositivos IoT e ingesta de telemetría. |
| `notifications` | Bandeja de avisos a los usuarios y notificaciones push con Expo. |
| `safety` | Incidencias del viaje, alertas SOS y centro de seguridad (contactos de confianza y viaje compartido). |
| `inspections` | Chequeo previo del bus antes de cada viaje. |
| `monitoring` | Alertas automáticas de la flota (velocidad, GPS sin señal, batería baja) y zonas de riesgo. |
| `ratings` | Calificaciones de los viajes y de los conductores. |
| `conduct` | Reportes de pasajeros, suspensiones y apelaciones. |
| `support` | Ayuda y soporte: conversaciones con la central, preguntas frecuentes y objetos perdidos. |
| `reports` | Panel del administrador, reportes descargables y resumen del día del conductor. |

Cada contexto sigue la misma estructura en capas:

```
contexts/<contexto>/
├── domain/          # Entidades, value objects, eventos y repositorios (interfaces)
├── application/     # Casos de uso / servicios de aplicación
├── infrastructure/  # Implementaciones: persistencia, mensajería, clientes externos
└── api/             # Routers FastAPI (adaptadores de entrada)
```

## Primeros pasos

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
Documentación interactiva en http://localhost:8000/docs y estado en `/health`. Arquitectura, endpoints y decisiones en [`backend/README.md`](backend/README.md). Para conectar la app con la API: [`backend/GUIA_API.md`](backend/GUIA_API.md).

### Mobile
```bash
cd mobile
npm install
npx expo start
```
Estructura de carpetas, tema y convenciones de la app en [`mobile/docs/ARQUITECTURA.md`](mobile/docs/ARQUITECTURA.md).

## Pendientes y decisiones abiertas

Lo que está en revisión, lo que sigue y lo que hay que decidir como equipo está en [`docs/PENDIENTES.md`](docs/PENDIENTES.md).

## Flujo de ramas

- `main`: única rama de integración, protegida. Solo se actualiza mediante pull request con la aprobación de un revisor de [`CODEOWNERS`](.github/CODEOWNERS).
- `feature/USR-<n>-<nombre>`: una rama por tarea de Jira, con PR hacia `main`. Los commits y el PR llevan la clave de la tarea (por ejemplo `USR-53`).
- La rama `develop` quedó de la estructura inicial y ya no se usa.

## Equipo

- [@AndyA14](https://github.com/AndyA14)
- [@JosephP2001](https://github.com/JosephP2001)
- [@carlos-1200pro](https://github.com/carlos-1200pro)
- [@Petterouski](https://github.com/Petterouski)
