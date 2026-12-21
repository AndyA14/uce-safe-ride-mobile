# Pendientes, planes y decisiones abiertas

Contexto compartido del equipo: qué está en revisión, qué sigue y qué hay que decidir.
Las tareas se siguen en [Jira (USR)](https://uce-safe-ride-movile.atlassian.net/issues?jql=project%20%3D%20USR);
este archivo resume y conecta lo que está repartido entre Jira, los PRs y las conversaciones.

**Última actualización:** 19/12/2026

## Cómo mantenerlo

- Quien abre, fusiona o descarta algo de esta lista la actualiza en el mismo PR (o en uno corto aparte).
- Una decisión tomada pasa a "Decisiones tomadas" con la fecha y quién la tomó; no se borra.
- Lo que tenga tarea en Jira lleva su clave (USR-n). Lo que todavía no la tiene se marca *sin tarea*.

## En revisión

| PR | Qué | Autor | Estado |
|---|---|---|---|
| [#43](https://github.com/AndyA14/uce-safe-ride-mobile/pull/43) | Ayuda y soporte: conversaciones con la central y preguntas frecuentes | @AndyA14 | Esperando revisión |
| [#44](https://github.com/AndyA14/uce-safe-ride-mobile/pull/44) | Objetos perdidos y encontrados | @AndyA14 | Esperando revisión; depende de #43 (se fusiona después) |
| [#45](https://github.com/AndyA14/uce-safe-ride-mobile/pull/45) | Horarios semanales y suscripciones con reserva automática | @AndyA14 | Esperando revisión; depende de #44 (se fusiona después) |
| [#46](https://github.com/AndyA14/uce-safe-ride-mobile/pull/46) | Paradas cercanas y sección "Para ti" | @AndyA14 | Esperando revisión; depende de #45 (se fusiona después) |
| [#47](https://github.com/AndyA14/uce-safe-ride-mobile/pull/47) | Zonas de riesgo y alerta automática al entrar en una | @AndyA14 | Esperando revisión; depende de #46 (se fusiona después) |
| [#48](https://github.com/AndyA14/uce-safe-ride-mobile/pull/48) | Recibos de las notificaciones push de Expo | @AndyA14 | Esperando revisión; depende de #47 (se fusiona después) |

## Próximos pasos

### Backend

| Qué | Para qué | Estado |
|---|---|---|
| Despliegue gratuito del backend con PostgreSQL | Que la app se pruebe desde el teléfono contra un servidor real | Bloqueado: ver decisión 1 |
| Guía de la API para la app móvil (flujos por rol, errores `409`, ejemplo del WebSocket) | Que el equipo móvil consuma la API sin leer el código | *Sin tarea*. Conviene esperar a que se fusionen #34 y #36, que cambian la API |
| Corregir el README raíz: dice que se trabaja en `develop` (todo va a `main` por PR) y lista 9 contextos, pero hoy hay más (`inspections`, `monitoring`, `ratings`, `reports`, entre otros) | Que quien llega al repo vea el flujo y la arquitectura reales | *Sin tarea* |
| Correr toda la suite de pruebas contra PostgreSQL en CI (hoy solo las migraciones; el resto usa SQLite) | Detectar diferencias entre SQLite y PostgreSQL | USR-26 (@AndyA14) |

### App móvil (`mobile/`)

- La carpeta sigue con la estructura inicial: todavía no consume la API.
- Para empezar a conectarla ya existen el script de datos de prueba (`backend/scripts/seed_demo.py`) y el simulador de GPS (`backend/scripts/gps_simulator.py`); ver `backend/README.md`.
- Ver decisión 3.

### Diseño y documentación

- USR-27: navegación y prototipado final en Figma (asignada a carlospatinoarce1205).
- USR-28: pantallas del estudiante y línea gráfica en Figma (asignada a Petter Rodriguez).
- USR-19: documentar en Confluence roles, pantallas y flujos del prototipo (asignada a carlospatinoarce1205).

## Decisiones abiertas

### 1. ¿Dónde desplegamos el backend?

- **Bloquea:** probar la app desde el teléfono y la demo.
- **Opciones** (todas con plan gratuito y PostgreSQL; revisar sus límites actuales antes de elegir):
  - **Render:** el más sencillo de configurar desde GitHub. El servicio gratuito se duerme tras un rato sin uso (la primera petición tarda) y la base gratuita caduca a los pocos meses.
  - **Railway:** no se duerme, pero el plan gratuito es un crédito mensual limitado.
  - **Fly.io:** más control (corre el `Dockerfile` que ya existe); configuración algo más técnica.
- **Decide:** el equipo. Quien elija el servicio crea la cuenta y comparte el acceso; con eso se prepara la configuración y la guía de despliegue en un PR.

### 2. ¿Cerramos en Jira las tareas que el código ya cubre y registramos el trabajo sin tarea?

- USR-23 (migraciones con Alembic) y USR-24 (push con Expo) siguen en "Por hacer", pero el código ya está en `main`. USR-25 (cámaras y velocidad) está en parte: las alertas de velocidad existen.
- Los PRs #19 a #34 no tienen tarea en Jira, así que el tablero no refleja el avance real.
- **Propuesta:** que @AndyA14 revise y cierre sus tareas, y acordar que cada PR tenga su tarea (USR-n en la rama, los commits y el título).
- **Decide:** @AndyA14 y @JosephP2001.

### 3. ¿Cuándo y cómo empieza la app móvil a usar la API?

- El backend ya cubre los flujos principales (registro, viajes, reservas, abordaje con QR, mapa en vivo, SOS, notificaciones), pero la app todavía no los consume.
- **Hay que acordar:** quién arranca la integración, por qué pantallas (sugerencia: inicio de sesión y lista de viajes del estudiante) y si se espera al despliegue (decisión 1) o se empieza con el backend local.
- **Deciden:** quienes trabajan en la app móvil.

### 4. ¿Hardware real para la demo final?

- Por presupuesto, todo el IoT (GPS, sensores) se simula; el simulador de GPS habla con la API igual que un equipo real, así que cambiar a hardware no requiere tocar el backend.
- **Hay que acordar:** si se compra un equipo barato (por ejemplo, un GPS con microcontrolador) solo para la demo final, y quién lo hace.
- **Decide:** el equipo, cerca de la fecha de la demo.

## Decisiones tomadas

| Fecha | Decisión | Quién |
|---|---|---|
| 13/12/2026 | Todo lo de IoT (GPS, sensores, cámaras) se simula con herramientas gratuitas; hardware barato solo para una demo final | @JosephP2001 |
| 13/12/2026 | Todo cambio entra a `main` por PR con al menos una aprobación (CODEOWNERS: @AndyA14, @JosephP2001) | Equipo |
| 19/12/2026 | Un viaje programado que no inició 3 horas después de su salida se cancela solo, sin avisos (USR-41) | @JosephP2001 |
