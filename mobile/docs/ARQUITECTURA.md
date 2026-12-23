# Arquitectura de la app móvil

La app (React Native, Expo SDK 58 y TypeScript) se organiza por módulos con Domain-Driven Design (DDD). Cada módulo corresponde a un contexto del backend y usa sus mismos nombres, para que sea fácil pasar de un lado al otro. Los componentes visuales compartidos siguen Atomic Design.

## Estructura de `mobile/src/`

Lo que existe hoy:

```
src/
├── app/
└── shared/
    ├── api/
    ├── config/
    │   ├── env.ts
    │   ├── brand.js
    │   └── brand.d.ts
    ├── theme/
    │   ├── colors.ts
    │   ├── typography.ts
    │   ├── spacing.ts
    │   ├── radius.ts
    │   ├── elevation.ts
    │   ├── ThemeProvider.tsx
    │   ├── layout.ts
    │   └── index.ts
    └── ui/
        ├── atoms/
        │   ├── Icon.tsx
        │   ├── Button.tsx
        │   ├── IconButton.tsx
        │   ├── Badge.tsx
        │   ├── RouteBadge.tsx
        │   ├── Chip.tsx
        │   ├── Switch.tsx
        │   ├── Avatar.tsx
        │   ├── Progress.tsx
        │   ├── Logo.tsx
        │   ├── KunturAvatar.tsx
        │   └── index.ts
        ├── molecules/
        │   ├── InputField.tsx
        │   ├── SearchBar.tsx
        │   ├── ListItem.tsx
        │   ├── StatTile.tsx
        │   ├── AlertCard.tsx
        │   ├── StopTimelineItem.tsx
        │   ├── SegmentedControl.tsx
        │   ├── SlideToConfirm.tsx
        │   ├── PaymentOption.tsx
        │   └── index.ts
        ├── organisms/
        └── templates/
```

Lo previsto para cada módulo (`modules/` todavía no existe):

```
src/modules/<contexto>/
├── domain/
├── application/
├── infrastructure/
├── presentation/
└── index.ts          # API pública del módulo
```

## Para qué sirve cada carpeta

| Carpeta | Qué contiene | Por qué existe |
|---|---|---|
| `app/` | Arranque, navegación y conexión entre módulos | Es el único lugar que conoce todos los módulos; así no dependen unos de otros para arrancar. |
| `shared/api/` | Cliente HTTP común y manejo de errores de la API | Todos los módulos llaman al backend de la misma forma. |
| `shared/config/` | Variables de entorno (`env.ts`): URL del servidor, de la API y del canal en vivo. Marca (`brand`): nombre de la app y de la mascota | Un solo lugar lee la configuración y avisa si falta algo. Un solo lugar define el nombre de la app y de la mascota. |
| `shared/theme/` | Colores, espacios y tipografía | La línea gráfica se cambia en un solo sitio. |
| `shared/ui/` | Componentes visuales reutilizables | Evita repetir botones, campos o tarjetas en cada módulo. |
| `modules/` | Las funciones de la app, una carpeta por contexto | Cada función se entiende y se cambia sin tocar las demás. |

Algo va en `shared/` solo si no pertenece a ningún contexto. Si habla de viajes, rutas o usuarios, va en su módulo.

### Archivos de `shared/theme/`

| Archivo | Qué contiene |
|---|---|
| `colors.ts` | Colores del Figma en modo claro y oscuro. |
| `typography.ts` | Fuentes y estilos de texto. |
| `spacing.ts` | Espacios. |
| `radius.ts` | Radios de las esquinas. |
| `elevation.ts` | Sombras. |
| `ThemeProvider.tsx` | Carga las fuentes, elige el modo según el teléfono y entrega el tema con `useTheme()`. |
| `layout.ts` | Forma de la pantalla, con `useLayout()`. |
| `index.ts` | API pública del tema. |

Todo se importa desde `@shared/theme`, no desde cada archivo:

```ts
import { useLayout, useTheme } from '@shared/theme';
```

### Átomos de `shared/ui/atoms/`

| Átomo | Variantes o tamaños | Props principales |
|---|---|---|
| `Icon` | 80 íconos (`IconName`) | `name`, `size` (24), `color`, `strokeWidth` (2), `accessibilityLabel` |
| `Button` | Variantes `primary`, `accent`, `secondary`, `on-dark`, `danger`, `success`; tamaños `lg` y `md` | `label`, `onPress`, `variant`, `size`, `icon`, `fullWidth`, `disabled`, `accessibilityLabel` |
| `IconButton` | `surface`, `on-brand`, `primary`, `accent` | `icon`, `onPress`, `variant`, `accessibilityLabel` (obligatoria), `disabled` |
| `Badge` | Tonos `success`, `warning`, `danger`, `info`, `neutral`, `on-dark` | `label`, `tone` |
| `RouteBadge` | Líneas `N`, `S`, `V`, `C` | `line`, `label`, `accessibilityLabel` |
| `Chip` | Sin seleccionar y seleccionado | `label`, `selected`, `icon`, `onPress`, `disabled` |
| `Switch` | Apagado y encendido | `value`, `onValueChange`, `accessibilityLabel` (obligatoria), `disabled` |
| `Avatar` | Tamaños `sm`, `md`, `lg` | `name`, `size`, `accessibilityLabel` |
| `Progress` | Una sola | `value` (de 0 a 1) |
| `Logo` | Tamaño libre (64 por defecto) | `size`, `accessibilityLabel` |
| `KunturAvatar` | Estados `neutral`, `pensando`, `alerta`; el modo claro u oscuro lo toma del tema | `state`, `size` (obligatoria, mínimo 32), `accessibilityLabel` |

Todos se importan desde `@shared/ui/atoms`, no desde cada archivo:

```ts
import { Button, Icon } from '@shared/ui/atoms';
```

- Los íconos son de Lucide (paquete `lucide-react-native`). Los 80 nombres salen del Figma.
- Los degradados de `Avatar` y `Progress` usan `expo-linear-gradient`; los íconos usan `react-native-svg`.
- `disabled` en `Button`, `IconButton`, `Chip` y `Switch` no está en el Figma. Se agregó porque la app lo necesita para bloquear acciones mientras se envía una petición, y no cambia el aspecto salvo la opacidad.
- Los valores que el Figma no define como variable (por ejemplo, las alturas de los botones y algunos radios) quedaron como constantes con nombre dentro de cada componente.
- `KunturAvatar` usa las imágenes exportadas del Figma en `assets/kuntur/`: 6 PNG de 480 × 480, cada una un círculo con el anillo amarillo incluido. La imagen se elige por estado y por el modo del tema, sin recortes ni bordes extra.
- En `KunturAvatar`, `size` es obligatoria para no inventar un tamaño por defecto. El Figma pide un mínimo de 32 px: si se pasa menos, se usa 32.

### Moléculas de `shared/ui/molecules/`

| Molécula | Variantes o estados | Props principales |
|---|---|---|
| `InputField` | Normal, enfocado y con error | `label`, `icon`, `helperText`, `error` y las de `TextInput` (menos `style` y `accessibilityLabel`) |
| `SearchBar` | Con o sin botón de filtros | `onFilterPress`, `filterAccessibilityLabel` y las de `TextInput` (menos `style`) |
| `ListItem` | Tocable, informativa o con interruptor | `icon`, `title`, `description`, `badge`, `showChevron`, `onPress`, `accessibilityLabel`, `switchValue`, `onSwitchChange` |
| `StatTile` | Tonos `info`, `success`, `warning`, `danger` | `tone`, `icon`, `value`, `label` |
| `AlertCard` | Tonos `warning`, `success`, `danger`, `info` | `tone`, `title`, `description`, `icon` (`triangle-alert` por defecto) |
| `StopTimelineItem` | Estados `done`, `current`, `next`, `last` | `state`, `name`, `detail`, `time` |
| `SegmentedControl` | 2 o más opciones | `options`, `value`, `onChange` |
| `SlideToConfirm` | Acciones `start` y `end` | `action`, `onConfirm`, `disabled` |
| `PaymentOption` | Sin seleccionar y seleccionada | `title`, `description`, `icon`, `selected`, `onPress` |

Todas se importan desde `@shared/ui/molecules`, no desde cada archivo:

```ts
import { InputField, ListItem } from '@shared/ui/molecules';
```

- `InputField`: el halo del enfoque usa el token `brand.primary18`. En el Figma es azul fijo al 15 %, que no se vería en modo oscuro.
- `SearchBar`: sin `onFilterPress` no se dibuja la burbuja de filtros.
- `ListItem`: la insignia, el interruptor y la flecha son opcionales. Con interruptor no se permite `onPress`; lo controla el tipo de las props.
- `StatTile`: el ícono tiene un solo color por tono. En el Figma algunos trazos salen en `text.primary`.
- `StatTile`: la etiqueta lleva un ajuste para que Android no recorte las letras con trazo hacia abajo.
- `AlertCard`: el tono `danger` se expone como alerta accesible.
- `StopTimelineItem`: el alto mínimo es 64 (en el Figma es fijo). El estado `last` no dibuja la línea.
- `SlideToConfirm`: el arrastre usa `PanResponder` y `Animated`, sin librerías, y confirma al pasar el umbral `CONFIRM_THRESHOLD`. La sombra es la del Figma. Incluye la acción de accesibilidad `activate`.
- `SlideToConfirm`: `disabled` no está en el Figma. Solo baja la opacidad y bloquea el gesto, para bloquear mientras se envía la petición.
- `PaymentOption`: el padding se ajusta según el grosor del borde, para que el contenido no se mueva al seleccionar.
- Los números sin token quedaron como constantes con nombre dentro de cada componente.

## DDD en el frontend

**El backend manda.** Las reglas de negocio (cupos, horarios, suspensiones, permisos) se aplican en el backend y la app no las duplica: muestra el resultado y los errores que recibe. La app sí puede revisar un formulario antes de enviarlo, como un campo vacío, para ayudar a la persona.

| Capa | Qué contiene | Ejemplo en `trips` |
|---|---|---|
| `domain/` | Modelos del cliente, con los mismos nombres que el backend, e interfaces de los repositorios. Sin React ni HTTP. | `Trip`, `Reservation`, `TripRepository` |
| `application/` | Casos de uso del cliente: lo que la persona puede hacer. | Reservar un viaje |
| `infrastructure/` | Adaptadores hacia el exterior: HTTP, WebSocket, almacenamiento seguro del token, GPS y notificaciones push. | Repositorio que llama a `/trips` |
| `presentation/` | Pantallas, y los componentes y hooks propios del módulo. | Pantalla de próximos viajes |

Los adaptadores convierten las respuestas de la API (por ejemplo, `trip_id`) en los modelos de `domain/` (`tripId`). Si la API cambia, el ajuste queda en `infrastructure/`.

## Atomic Design en `shared/ui/`

| Nivel | Qué es | Ejemplos |
|---|---|---|
| `atoms/` | Pieza mínima | Botón, ícono, insignia (Badge) |
| `molecules/` | Unos pocos átomos con una función | Campo de texto, buscador, ítem de lista, tarjeta de alerta |
| `organisms/` | Sección completa de una pantalla | Encabezado, formulario |
| `templates/` | Distribución de una pantalla, sin datos | Pantalla con encabezado y contenido desplazable |

- Cada nivel usa solo niveles inferiores.
- Estos componentes reciben todo por props: no llaman a la API ni conocen los módulos.
- Las pantallas ("pages" en Atomic Design) están en `presentation/` de cada módulo.
- Un componente que solo usa un módulo se queda en ese módulo.

## Pantallas y proporciones

La app debe verse bien en 9:16 (vertical), 16:9 (horizontal) y 1:1 (cuadrada). `app.config.ts` tiene `orientation: 'default'` para permitir el giro.

El hook `useLayout()`, en `shared/theme/layout.ts`, devuelve el tamaño de la ventana y su forma (`shape`) según la proporción ancho ÷ alto. Se actualiza al girar el teléfono.

| Proporción | Forma | `shape` |
|---|---|---|
| Menor a 0,8 | Vertical | `portrait` |
| De 0,8 a 1,25 | Cuadrada | `square` |
| Mayor a 1,25 | Horizontal | `landscape` |

**Previsto, todavía no implementado (USR-48):** las plantillas de `shared/ui/templates/` y el componente `Screen` usarán `useLayout()` para adaptarse a cada forma.

Los componentes usan flex y no anchos fijos.

## Reglas de importación

1. **Un módulo se importa solo por su `index.ts`**, nunca por sus carpetas internas.
2. **Las capas dependen hacia adentro**, hacia `domain/`:

   | Capa | Puede importar de su módulo |
   |---|---|
   | `domain/` | Nada |
   | `application/` | `domain/` |
   | `infrastructure/` | `application/` y `domain/` |
   | `presentation/` | `application/` y `domain/` |

   `presentation/` no importa `infrastructure/`: la implementación concreta se conecta desde `app/`.
3. **`shared/` no importa de `modules/` ni de `app/`**, y los módulos no importan de `app/`.

```ts
import { Trip } from '@modules/trips';             // Correcto
import { Trip } from '@modules/trips/domain/Trip'; // Incorrecto: entra al interior del módulo
```

Por ahora estas reglas se cuidan en la revisión de cada PR; ninguna herramienta las comprueba.

## Alias

Están definidos en `mobile/tsconfig.json`:

| Alias | Carpeta |
|---|---|
| `@app/*` | `src/app/*` |
| `@shared/*` | `src/shared/*` |
| `@modules/*` | `src/modules/*` |

Dentro de un mismo módulo se usan rutas relativas (`../domain/Trip`).

## Contextos del backend y módulos

Cada módulo se crea en la tarea que lo usa, no antes.

| Contexto | Qué resuelve | Módulo en la app |
|---|---|---|
| `identity` | Cuentas, sesión y roles | Previsto |
| `fleet` | Buses y conductores | Previsto |
| `transit` | Rutas, paradas y paradas cercanas | Previsto |
| `riders` | Perfil del estudiante, favoritas, recordatorios y sección Para ti | Previsto |
| `trips` | Viajes, reservas, abordaje y horarios semanales con suscripción y reserva automática | Previsto |
| `tracking` | Posición del bus en vivo y hora de llegada | Previsto |
| `devices` | Equipos IoT de los buses | **No tendrá** |
| `notifications` | Avisos, notificaciones push y plantillas de avisos | Previsto |
| `safety` | SOS, incidencias, contactos de confianza y viaje compartido | Previsto |
| `inspections` | Chequeo previo del bus | Previsto |
| `monitoring` | Alertas automáticas de la flota y zonas de riesgo | Previsto |
| `ratings` | Calificación de los viajes | Previsto |
| `conduct` | Reportes de pasajeros, suspensiones y apelaciones | Previsto |
| `reports` | Panel, reportes y resumen del día del conductor | Previsto |
| `support` | Ayuda: preguntas frecuentes y conversaciones con la central; objetos perdidos y encontrados | Previsto |

Los horarios semanales (`/schedules`) son parte de `trips` y las zonas de riesgo (`/risk-zones`) de `monitoring`; por eso no tienen módulo aparte.

`devices` no tiene módulo porque la app no maneja los equipos IoT: ellos envían sus datos directamente al backend y el administrador los registra con la API. La app recibe las posiciones a través de `tracking`.

**Pagos/saldo y asistente** todavía no tienen contexto en el backend, así que tampoco tienen módulo aquí. Se decidirá cuando el backend los defina.

El detalle de los endpoints está en [`backend/README.md`](../../backend/README.md).

## Cómo ejecutar la app

1. Instala las dependencias y crea tu `.env`:

   ```bash
   cd mobile
   npm install
   cp .env.example .env
   ```

2. En `.env`, ajusta `EXPO_PUBLIC_API_URL` según dónde abras la app:

   | Dónde | Valor |
   |---|---|
   | Emulador de Android | `http://10.0.2.2:8000` |
   | Celular físico | `http://<IP de tu PC>:8000` |

   Para el celular físico, arranca el backend con `uvicorn app.main:app --reload --host 0.0.0.0`; sin `--host` solo acepta conexiones de la propia PC.

3. Inicia Expo:

   ```bash
   npx expo start
   ```

4. Escanea el QR con Expo Go. El celular y la PC deben estar en la misma red wifi.

### Probar con el backend local

1. Levanta el backend:

   ```bash
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0
   ```

2. Carga los datos de prueba (con la API corriendo):

   ```bash
   python -m scripts.seed_demo --base-url http://localhost:8000
   ```

   Crea estas cuentas, todas con la contraseña `SafeRideDemo2026`:

   | Rol | Correo |
   |---|---|
   | Estudiante | `estudiante1@uce.edu.ec`, `estudiante2@uce.edu.ec`, `estudiante3@uce.edu.ec` |
   | Conductor | `conductor1@uce.edu.ec`, `conductor2@uce.edu.ec` |

3. Para ver un bus moviéndose, usa el simulador de GPS:

   ```bash
   python -m scripts.gps_simulator --device-key <clave del GPS> --route "Sur - UCE"
   ```

   La clave del GPS la muestra `seed_demo`. Para que el bus se vea en el mapa en vivo, el conductor de ese bus debe tener el viaje en curso.

4. La documentación interactiva de la API está en `http://<IP de tu PC>:8000/docs`.

## Notas

- **`expo-types.d.ts`** enlaza los tipos de Expo (por ejemplo, `process.env`) con TypeScript.
- **Aviso "Using src/app as the root directory for Expo Router":** Expo lo muestra solo porque la carpeta se llama `app`. No se usa Expo Router; la navegación será React Navigation.
- **Nombre de la app y de la mascota:** están en `shared/config/brand.js` (hoy "Ñan" y "Kuntur"); `app.config.ts` y la pantalla los leen de ahí. El nombre Ñan es provisional: en el Figma la página "Marca · Ñan" aún está vacía. `brand.js` es JavaScript a propósito: Expo carga `app.config.ts` con Node puro, que no entiende TypeScript ni los alias (`@shared/...`). Por eso `app.config.ts` lo importa con ruta relativa, y `brand.d.ts` le da los tipos al resto del código.
- **Imágenes de la marca:** `assets/nan-icon.png` (ícono Ñan, 960 × 960) y `assets/kuntur/` vienen exportadas del Figma. El ícono todavía no está configurado como ícono de la app. Las poses de Kuntur (`Kuntur/Pose`) no se exportaron: se exportarán cuando alguna pantalla las use.
- **Pruebas que importan `@shared/theme`:** fallan en Jest con "Cannot find module 'expo-asset'" (está solo dentro de `node_modules/expo/node_modules/`). Mientras tanto se usa `jest.mock('@shared/theme', ...)`, como en `tests/src/shared/ui/atoms/KunturAvatar.test.ts`. Queda pendiente para el equipo; no se arregló aquí.
