# Arquitectura de la app móvil

La app (React Native, Expo SDK 58 y TypeScript) se organiza por módulos con Domain-Driven Design (DDD). Cada módulo corresponde a un contexto del backend y usa sus mismos nombres, para que sea fácil pasar de un lado al otro. Los componentes visuales compartidos siguen Atomic Design.

## Estructura de `mobile/src/`

Lo que existe hoy:

```
src/
├── app/
│   ├── AppRoot.tsx                 # Raíz: proveedores, barra de estado y navegación
│   ├── rootTheme.ts                # Modo del tema y estilo de la barra de estado
│   ├── navigation/
│   │   ├── RootNavigator.tsx       # Elige las pestañas según el rol
│   │   ├── RoleTabsNavigator.tsx   # 4 pestañas por rol, sin barra propia
│   │   ├── RoleBottomNav.tsx       # BottomNav conectada a la navegación
│   │   ├── roleTabs.ts             # Rutas de cada pestaña por rol
│   │   └── TemporaryTabScreen.tsx  # TEMPORAL: pantalla de prueba de cada pestaña
│   └── session/
│       └── useSessionRole.tsx      # Rol de la sesión (TEMPORAL, con selector de prueba)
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
    ├── toast/
    │   ├── ToastProvider.tsx
    │   ├── toastLayout.ts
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
        │   ├── ActionMenu.tsx
        │   └── index.ts
        ├── organisms/
        │   ├── TopBar.tsx
        │   ├── BottomNav.tsx
        │   ├── TripCard.tsx
        │   ├── DriverCard.tsx
        │   ├── ScreenState.tsx
        │   ├── BoardingToast.tsx
        │   ├── NextStopBanner.tsx
        │   ├── RouteCardCompact.tsx
        │   ├── LiveBusHero.tsx
        │   ├── CashCodeCard.tsx
        │   ├── PaymentSummary.tsx
        │   ├── DigitalCard.tsx
        │   ├── SensorTile.tsx
        │   ├── ChartCard.tsx
        │   ├── ChatInput.tsx
        │   ├── PushNotification.tsx
        │   ├── PlacesCarousel.tsx
        │   ├── PermissionIllustration.tsx
        │   ├── ChatBubble.tsx
        │   ├── Toast.tsx
        │   ├── UndoToast.tsx
        │   ├── RouteMenuOverlay.tsx
        │   ├── bottomNavTabs.ts
        │   ├── driverRating.ts
        │   ├── screenStateConfig.ts
        │   ├── organismLabels.ts
        │   ├── chartMath.ts
        │   ├── placesCarouselMath.ts
        │   ├── undoToastMath.ts
        │   ├── routeMenuOverlayLayout.ts
        │   └── index.ts
        └── templates/
            ├── Screen.tsx               # Base: fondo, área segura y ancho máximo
            ├── DashboardTemplate.tsx    # Dashboard con hero
            ├── ListTemplate.tsx         # Lista con filtros
            ├── DetailTemplate.tsx       # Detalle / formulario
            ├── RechargeTemplate.tsx     # Recarga y saldo
            ├── ChatTemplate.tsx         # Chat del asistente
            ├── MapPanelTemplate.tsx     # Mapa + panel
            ├── BottomSheet.tsx          # Panel inferior de 3 alturas (interno)
            ├── TemplateBottomNav.tsx    # BottomNav fija abajo (interno)
            ├── screenLayout.ts          # Área segura y ancho del contenido
            ├── bottomSheetMath.ts       # Alturas y arrastre del panel
            ├── mapPanelLayout.ts        # Modo y ancho del panel según la forma
            └── index.ts                 # API pública de las plantillas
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
| `shared/toast/` | Avisos (`ToastProvider` y `useToast()`) | Cualquier módulo muestra un aviso sin importar de `app/`. |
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
| `Icon` | 80 íconos (`IconName`) | `name`, `size` (24), `color`, `strokeWidth` (2), `fill`, `accessibilityLabel` |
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
- Dos cambios hechos para los organismos (USR-47):
  - `Icon` acepta `fill` (opcional) para íconos rellenos, como las estrellas de `DriverCard` y la de favorita de `RouteCardCompact`. Solo se pasa a Lucide si llega; si no, se mantiene el relleno `none` por defecto.
  - `RouteBadge` exporta `getLineStyle(line, colors)`, los colores de cada línea, para que `TripCard` pinte su franja con el mismo color que la insignia.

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
| `ActionMenu` | Una sola (USR-87) | `options` (`icon`, `label`, `onPress` de cada opción) |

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

### Organismos de `shared/ui/organisms/`

| Uso | Organismo | Para qué sirve |
|---|---|---|
| Estructura de pantalla | `TopBar` | Barra superior: saludo con avatar (`greeting`) o botón para volver con título (`back`), con la campana de notificaciones. |
| | `BottomNav` | Barra inferior con 4 pestañas según el rol. |
| | `ScreenState` | Pantalla vacía, con error, sin conexión o sin ubicación, con un botón opcional. |
| Viajes y rutas | `TripCard` | Un viaje: ruta, estado, paradas, minutos que faltan, salida, asientos y bus. |
| | `RouteCardCompact` | Tarjeta pequeña de una ruta para carruseles, con favorita y próximo bus. |
| | `PlacesCarousel` | Paradas cercanas en una fila desplazable, con foto, nombre y detalle. |
| | `NextStopBanner` | Siguiente parada: distancia, nombre, personas esperando y hora de llegada. |
| | `LiveBusHero` | El bus en vivo sobre el mapa, con la píldora "En vivo" y los minutos de llegada. |
| | `DriverCard` | El conductor: foto, verificado, nombre, calificación y un detalle. |
| | `BoardingToast` | Resultado del abordaje al leer un QR (`ok` o `error`). |
| Pagos y carnet | `CashCodeCard` | Código para pagar en efectivo al subir. |
| | `PaymentSummary` | Resumen del viaje que se paga: ruta, salida, paradas, zona y precio. |
| | `DigitalCard` | Carnet digital del estudiante con el QR. |
| Flota y reportes | `SensorTile` | Un sensor del bus (por ejemplo la velocidad) con mini-gráfica y estado. |
| | `ChartCard` | Gráfica de barras con título y variación. |
| Asistente y avisos | `ChatBubble` | Mensaje del chat, de Kuntur (con su avatar) o del usuario. |
| | `ChatInput` | Campo para escribir con el botón de enviar. |
| | `PushNotification` | Aviso de la app con ícono, nombre, hora, título y texto. |
| | `PermissionIllustration` | Ilustración de un permiso (ubicación, cámara, teléfono, notificaciones) por solicitar o denegado. |
| | `Toast` | Aviso breve con ícono y texto (USR-87). |
| | `UndoToast` | Aviso con «Deshacer» y cuenta regresiva (USR-87). |
| | `RouteMenuOverlay` | Velo con la tarjeta de una ruta y su menú de acciones (USR-87). |

Todos se importan desde `@shared/ui/organisms`, no desde cada archivo:

```ts
import { TripCard, TopBar } from '@shared/ui/organisms';
```

**Lógica pura en archivos aparte.** Lo que no dibuja vive en archivos sin imports de `@shared/theme` ni de componentes, y no se exporta en `index.ts`:

| Archivo | Qué contiene |
|---|---|
| `bottomNavTabs.ts` | Pestañas de `BottomNav` por rol. |
| `driverRating.ts` | Estrellas y texto de reseñas de `DriverCard`. |
| `screenStateConfig.ts` | Ícono, botón y textos por defecto de cada estado de `ScreenState`. |
| `organismLabels.ts` | Frases de accesibilidad de los organismos. |
| `chartMath.ts` | Cálculos de las gráficas de `SensorTile` y `ChartCard`. |
| `placesCarouselMath.ts` | Ancho de cada parada de `PlacesCarousel`. |
| `undoToastMath.ts` | Cuenta regresiva de `UndoToast`. |
| `routeMenuOverlayLayout.ts` | Ancho de la tarjeta y el menú de `RouteMenuOverlay`. |

Sus pruebas están en `tests/src/shared/ui/organisms/`, con la misma estructura que `src/`. La lógica va aparte porque las pruebas que importan `@shared/theme` fallan en Jest por `expo-asset` (ver Notas); si una prueba necesita el tema, usa `jest.mock('@shared/theme', ...)`. No hay librería para probar el dibujo de los componentes (ni `@testing-library/react-native` ni `react-test-renderer`), así que el aspecto se revisa en el teléfono.

**Huecos para contenido de fuera (slots) y decisiones:**
- `LiveBusHero` recibe el mapa como `children`. Si no llega, muestra un color liso `colors.map.land`.
- `DigitalCard` recibe el QR en la prop `qr`. Si no llega, muestra el ícono `qr-code`.
- `PlacesCarousel` muestra un recuadro neutro (`bg.surfaceAlt` con el ícono `map-pin`) si la parada no trae `image`.
- Quedan fuera de USR-47, pendientes de acordar con el equipo: los componentes de mapa (MapView, BusMarker, StopMarker, UserDot) y las librerías de mapa, QR y gráficas. Las gráficas de hoy son propias: `SensorTile` usa `react-native-svg` y `ChartCard` dibuja las barras con vistas.

**Accesibilidad.** Cada organismo se anuncia como un solo elemento, con una frase armada en `organismLabels.ts`; las partes vacías se saltan. Por ejemplo:
- `TripCard`: "Ruta N1, Ruta Norte, A tiempo. De La Prensa a UCE · Ciudadela, en 6 minutos."
- `ChatBubble`: "Kuntur dice: ¿A dónde vas hoy?" (el nombre sale de `brand.mascotName`).

**Desviaciones del Figma** (cada una está comentada en su componente):
- Los anchos se adaptan al contenedor; el Figma usa anchos fijos (342, 358…).
- Lo tocable baja la opacidad a 0,85 al presionarlo (`TripCard`, `RouteCardCompact`, `PushNotification`, `PlacesCarousel`, `BottomNav`); el Figma no lo define.
- `TopBar`, `ScreenState` y `RouteCardCompact`: la campana, el botón y la estrella solo aparecen si hay qué hacer o mostrar.
- `ChartCard`: la barra más alta mide 98 (en el Figma 110, recortada por el área de 120). `deltaTone` permite mostrar una caída en otro color; en el Figma siempre es verde.
- `TripCard`: en pantallas angostas los datos de salida, asientos y bus pasan a una segunda línea.
- `DriverCard`: el desenfoque del brillo se imita con un degradado radial, y el nombre queda centrado si ocupa dos líneas.
- `LiveBusHero`: la píldora y el panel quedan a 12 del borde derecho (9 en el Figma).
- `PushNotification`: el título se corta en 2 líneas y el cuerpo en 3.
- `ChatBubble`: la burbuja tiene un ancho máximo de 250/342 del contenedor (fijo de 250 en el Figma).
- `PlacesCarousel`: cada parada mide min(107, (ancho − 20) / 3), para que quepan 3 completas en pantallas angostas.
- `PermissionIllustration`: la opacidad de las sombras de "solicitar" y de la insignia es aproximada, porque el Figma no deja leerla.
- Textos en estilo `overline` (letra 13 con interlineado 12): `DigitalCard` y `NextStopBanner` llevan un ajuste por abajo y `PushNotification` uno por arriba (la tilde de "Ñan"), para que Android no los recorte.
- Los números sin token quedaron como constantes con nombre dentro de cada componente.

**Preguntas abiertas para el equipo:**
1. **Modo oscuro.** Allí `brand.primary` es amarillo (`#FFC400`), así que los degradados que lo usan pasan por amarillo. El prototipo solo muestra el modo claro: ¿qué se hace en oscuro?
   - `DriverCard`, `NextStopBanner`, `DigitalCard` y `PermissionIllustration` llevan texto o ícono blanco (`text.onBrand`) encima, con poco contraste.
   - En `DigitalCard`, "Carnet digital" es amarillo (`status.warning`) sobre amarillo.
   - En `PushNotification`, el ícono del bus también es amarillo sobre el degradado.
   - En `ChartCard`, la barra destacada pasa por amarillo, pero no lleva texto encima.
   - `BoardingToast` (`ok`) queda verde claro (`#22C55E`, contador `#6EE7B7`) con texto verde oscuro (`status.onSuccess`, `#052E16`), no blanco.
   - Todo sigue los tokens del Figma.
2. **`overline` en Android.** El token (letra 13, interlineado 12) recorta las tildes y las letras con cola. Hoy hay arreglos locales: por abajo en `DigitalCard` y `NextStopBanner` (`OVERLINE_CLIP_FIX`) y en `StatTile`, y por arriba en `PushNotification`. Subir el interlineado del token a 16 haría el `Badge` de 26 de alto (22 en el Figma) y cambiaría los 9 componentes que usan `overline`. Queda a decisión del equipo.
3. **Pista en `PlacesCarousel`.** Con más de 3 paradas el carrusel se desliza, pero no se ve ninguna parada a medias que avise de que hay más; el Figma solo dibuja 3. ¿Se quiere una pista visual?

### Plantillas (Atomic Design)

Una plantilla es un componente de `shared/ui/templates/` que recibe los bloques de la pantalla por props (`ReactNode`) y decide su posición, sus márgenes y cómo se adaptan a las 3 proporciones. No contiene datos ni lógica de negocio: cada bloque llega armado desde la pantalla.

**`Screen`** es la base de casi todas las plantillas:
- Pinta el fondo `bg.app` en toda la ventana, también fuera del ancho máximo.
- Respeta el área segura: arriba `max(inset, 54)` y abajo `max(inset, 34)`.
- En vertical el contenido ocupa todo el ancho. En 1:1 y 16:9 se centra con un ancho máximo de 480. Con `fullWidth` usa todo el ancho en cualquier forma; lo usan las plantillas de dos columnas.
- No aplica margen lateral: el `TopBar` ya trae 24 y cada plantilla pone el 24 a sus bloques.
- No desplaza: cada plantilla decide dónde va el scroll.

| Plantilla | Componente | Props (bloques) | Vertical y cuadrada | Horizontal | Pantallas del prototipo |
|---|---|---|---|---|---|
| Dashboard con hero | `DashboardTemplate` | `topBar`, `hero`, `notice` (opcional), `mainCard`, `bottomNav` | Una columna: `topBar`, zona central con scroll (hero, aviso y tarjeta) y `bottomNav` fija abajo. | `fullWidth`. `topBar` arriba y dos columnas con su scroll: hero y aviso a la izquierda, tarjeta a la derecha. `bottomNav` centrada con tope de 480. | Inicio del estudiante, turno del conductor, panel admin. |
| Lista con filtros | `ListTemplate` | `header`, `search`, `filters` (opcional), `list`, `bottomNav` | Título, buscador y filtros fijos arriba; la lista ocupa el resto; `bottomNav` fija abajo. | `fullWidth`. Dos columnas: título, buscador y filtros con scroll a la izquierda, lista a la derecha. `bottomNav` como en Dashboard. | Rutas, horarios de conductores, mis viajes, usuarios, alertas, reportes de pasajeros, bitácora. |
| Detalle / formulario | `DetailTemplate` | `topBar`, `summary` (opcional), `content`, `action` | Una columna: `topBar`, zona central con scroll (resumen y contenido) y `action` fija abajo. | Igual que en vertical; el tope de 480 lo da `Screen`. | Login, registro, detalle de ruta, incidencia, reportar pasajero, cuenta suspendida, usuario. |
| Recarga y saldo | `RechargeTemplate` | `topBar`, `balance`, `content`, `notice` (opcional), `action` (opcional) | Una columna: `topBar` con margen de 24, zona central con scroll (saldo, contenido y aviso) y `action` fija abajo si llega. | Igual que en vertical; el tope de 480 lo da `Screen`. | Mi saldo, recargar saldo, reservar con saldo, recarga en efectivo, ingresos del conductor. |
| Chat del asistente | `ChatTemplate` | `topBar`, `context` (opcional), `conversation`, `quickReplies` (opcional), `input` | Una columna: `topBar`, contexto, conversación (ocupa el resto), respuestas rápidas e `input` fijo abajo. | `fullWidth`. Dos columnas: `topBar`, contexto y respuestas rápidas con scroll a la izquierda; conversación e `input` a la derecha. | Asistente de rutas, ayuda y soporte. |
| Mapa + panel | `MapPanelTemplate` | `map`, `controls`, `sheet`, `bottomNav` (opcional), `initialSnapIndex` | No usa `Screen`: mapa a pantalla completa, controles flotantes arriba y panel abajo. En vertical el panel se arrastra entre 3 alturas; en 1:1 queda fijo en la mitad inferior, con controles y `bottomNav` centrados con tope de 480. La `bottomNav` flota encima del panel. | Mapa a la izquierda y panel a la derecha a todo el alto, de 393 de ancho sin pasar de la mitad de la pantalla. Controles solo sobre el mapa; `bottomNav` dentro de la columna del panel. | Mapa en vivo, zonas de riesgo, flota, navegación del conductor (sin `bottomNav`), nueva ruta. |

Todas se importan desde `@shared/ui/templates`, no desde cada archivo:

```ts
import { DashboardTemplate, Screen } from '@shared/ui/templates';
```

**Panel inferior (`BottomSheet`).** Es propio, hecho con `PanResponder` y `Animated`, sin dependencias nuevas.
- Tiene 3 alturas: 174 (colapsado), 352 (medio, la inicial) y 584 (expandido). Ninguna pasa de la altura máxima que le da la plantilla.
- Se arrastra solo desde el grabber. Al soltar, va a la altura más cercana a donde llegaría en 150 ms a la velocidad del dedo, con una animación de 220 ms.
- Si cambian la altura máxima o las alturas (por ejemplo, al girar) y la actual queda fuera, vuelve a la más cercana. Al cambiar de modo, `MapPanelTemplate` lo vuelve a montar en su altura inicial.
- El contenido va dentro de un `ScrollView`.

**Piezas internas.** No se exportan en `index.ts`:

| Archivo | Qué contiene |
|---|---|
| `BottomSheet.tsx` | El panel inferior de `MapPanelTemplate`. |
| `TemplateBottomNav.tsx` | Coloca la `BottomNav` fija abajo en Dashboard y Lista. |
| `screenLayout.ts` | Área segura y ancho del contenido de `Screen`. |
| `bottomSheetMath.ts` | Alturas del panel, a cuál ir al soltar y límites del arrastre. |
| `mapPanelLayout.ts` | Modo, alturas y ancho del panel según la forma de la pantalla. |

Los tres archivos `.ts` son lógica pura, sin imports de `react-native` ni de `@shared/theme`, y sus pruebas están en `tests/src/shared/ui/templates/`.

**Medidas del prototipo aprobado:**
- Margen lateral de 24.
- Primer bloque a 54 del borde superior y 34 abajo.
- Controles del mapa a 59 del borde superior.
- Separación entre bloques: 16 en Dashboard, Lista y Detalle; 18 en Recarga; 14 en Chat.
- Radio de 32 en las esquinas superiores del panel.

**Uso:**
- `SafeAreaProvider` (de `react-native-safe-area-context`) debe envolver la raíz de la app. Cuando exista la raíz en `src/app/`, va por fuera de `ThemeProvider`.
- El bloque `map` de `MapPanelTemplate` debe llenar su contenedor (`flex: 1` o `StyleSheet.absoluteFill`).
- La `list` de `ListTemplate` y la `conversation` de `ChatTemplate` deben ser un `FlatList` o `ScrollView` propio: la plantilla no los envuelve en un `ScrollView`.

#### Desviaciones del Figma de USR-48

Cada una está comentada en su archivo con "No está en el Figma":
- **Tope de 480 en 1:1 y 16:9.** El contenido estirado a todo el ancho se vería mal.
- **`fullWidth` y dos columnas en horizontal** en Dashboard, Lista y Chat. Con el tope de 480 no caben dos columnas. En Chat cambia lo que decía Jira (contenido centrado): en una sola columna la conversación se quedaba sin altura con el teléfono girado.
- **Mapa + panel en horizontal y en 1:1.** En horizontal, el mapa va a la izquierda y el panel a la derecha, de 393 sin pasar de la mitad de la pantalla. En 1:1, el panel queda fijo en la mitad inferior. En los dos casos el panel tiene una sola altura y no se arrastra.
- **Las 3 alturas del panel.** El prototipo usa 174, 352, 445, 465 y 584; se acordaron 174, 352 y 584.
- **Scroll de la zona central** en las plantillas, para que la barra o la acción queden fijas aunque el contenido no quepa. **Scroll del contenido del panel**, porque en horizontal no cabe.
- **`keyboardShouldPersistTaps="handled"`** en Detalle y Recarga: tocar el botón con el teclado abierto no necesita dos toques.
- **`KeyboardAvoidingView` en Chat**: sin él, el teclado tapa el `ChatInput`.
- **`BottomNav` centrada con tope de 480 en horizontal**, para que no se estire a todo el ancho.
- **Controles del mapa a 59** frente al 54 del esquema de Plantillas: el prototipo usa 59.
- **Relleno inferior del panel.** Con `BottomNav` es 68 (su alto) + el margen inferior + 16; el prototipo usa de 108 a 123, no un valor único. Sin `BottomNav` es el margen inferior.
- **Acción opcional en Recarga**: Mi saldo no tiene botón.

#### Preguntas abiertas de USR-48

1. **Margen del `TopBar`.** Queda a 48 del borde en Mi saldo, Recargar saldo, Reservar con saldo y Recarga en efectivo (una instancia de 345 dentro de márgenes de 24), pero a 24 en Asistente de rutas (a todo el ancho). Es una inconsistencia del propio prototipo; se replicó cada una.
2. **Horizontal y 1:1.** El Figma no los define. En horizontal, el margen superior de 54 desperdicia espacio (el teléfono de lado mide unos 360 de alto); se podría usar solo el área segura.
3. **1:1 sin probar en dispositivo.** No se alcanza girando un teléfono; está cubierta por los tests de la lógica.
4. **Navegación de 3 botones de Android.** El área segura inferior (unos 44) es mayor que los 34 del Figma, así que la `BottomNav` queda justo sobre la barra.
5. **Panel en la altura baja.** Con `BottomNav`, en 174 casi todo el contenido del panel queda detrás de la nav.
6. **Contenido real.** Las pantallas nuevas deben usar el contenido real del Figma; las pruebas se hicieron con una pantalla temporal que no se commiteó.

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

**Implementado en USR-48:** las plantillas de `shared/ui/templates/` y el componente `Screen` usan `useLayout()` para adaptarse a cada forma. Ver [Plantillas (Atomic Design)](#plantillas-atomic-design).

Los componentes usan flex y no anchos fijos.

## Raíz de la app y navegación

`App.tsx` solo renderiza `AppRoot` (`src/app/AppRoot.tsx`). Los proveedores van en este orden, de afuera hacia adentro:

```
SafeAreaProvider › ThemeProvider › SessionRoleProvider › ToastProvider › RootNavigator
```

- **Fuentes y carga.** `ThemeProvider` carga las fuentes y no dibuja nada hasta tenerlas. Mientras tanto, `AppRoot` pinta el fondo `bg.app` del modo del teléfono y pone la barra de estado del mismo modo (`rootTheme.ts`), así no hay un destello de otro color antes de la primera pantalla. No se usa `expo-splash-screen`.
- **React Navigation y no Expo Router.** Expo Router trata `src/app/` como carpeta de rutas (cada archivo es una ruta), y aquí `src/app/` es el arranque y la conexión entre módulos. Con React Navigation los navegadores se arman en código y las pantallas siguen en `presentation/` de cada módulo. Paquetes: `@react-navigation/native`, `@react-navigation/native-stack`, `@react-navigation/bottom-tabs` y `react-native-screens`.
- **`RootNavigator`.** Un stack sin encabezado que monta solo las pestañas del rol actual (estudiante, conductor o admin). Al cambiar el rol se cambia de pestañas y no se puede volver a las del rol anterior. El fondo del navegador es `bg.app`.
- **`RoleTabsNavigator`.** 4 pestañas por rol, en el orden de la `BottomNav` del Figma (`roleTabs.ts`, comprobado contra `bottomNavTabs.ts` en los tests). La barra propia del navegador está oculta.
- **`RoleBottomNav`.** Es la `BottomNav` conectada a la navegación: marca la pestaña de la ruta actual y navega al tocar otra. Cada pantalla de pestaña la pasa a su plantilla en la prop `bottomNav`, y la plantilla la coloca como en el Figma (margen 24, 34 abajo; la `BottomNav` trae sus 68 de alto). Así la barra no se duplica.
- **`useSessionRole()`.** Es el único punto de donde la app lee el rol (`src/app/session/useSessionRole.tsx`). Hoy es **temporal**: un estado local que empieza en `student` y se cambia con un selector de prueba (`setRole`). Lo reemplaza la sesión del módulo identity: entonces devolverá el rol del usuario que inició sesión y `setRole` desaparecerá. Quien solo lee `role` no tendrá que cambiar.

**Cómo registrar una pantalla nueva en un rol:**
1. Crea la pantalla en `presentation/` de su módulo, con una plantilla de `@shared/ui/templates`, y expórtala en el `index.ts` del módulo.
2. Si es una pestaña, pasa `<RoleBottomNav />` en la prop `bottomNav` de la plantilla.
3. En `RoleTabsNavigator.tsx`, usa esa pantalla como `component` de su ruta en lugar de `TemporaryTabScreen`. Las rutas de cada rol están en `ROLE_TAB_ROUTES` (`roleTabs.ts`); no cambies su orden, que es el de la `BottomNav`.
4. Si no es una pestaña (por ejemplo un detalle que se abre encima), agrégala como `Stack.Screen` en `RootNavigator.tsx`, junto a las pestañas del rol que la usa. `RoleBottomNav` solo sabe marcar rutas de pestañas: en otra ruta marca la pestaña 1.

**Pantallas temporales.** `TemporaryTabScreen` (la misma en las 4 pestañas de cada rol) y el selector de rol de `useSessionRole` son solo para probar la navegación, la `BottomNav`, los avisos y el menú de ruta. Están marcados TEMPORAL (USR-87) y se reemplazan con las pantallas reales de cada módulo y la sesión de identity.

## Avisos y overlays

**Avisos (`@shared/toast`).** `ToastProvider` dibuja los avisos encima de la navegación, y cualquier módulo los muestra con `useToast()`, sin importar de `app/`:

```ts
const toast = useToast();
toast.show({ icon: 'check', message: 'Recordatorio creado' });
toast.showUndo({ title: 'Reserva cancelada', description: 'Ruta Norte · 06:30', onUndo: deshacer });
toast.hide();
```

- Un aviso a la vez: el nuevo reemplaza al anterior.
- `show` muestra un `Toast` que se va solo a los 3 s. `showUndo` muestra un `UndoToast` que se va a los 5 s, cuando su barra se vacía, o al tocar «Deshacer» (después de llamar a `onUndo`).
- Entran y salen con un fundido de 150 ms. No bloquean los toques fuera del aviso.
- Posición fija sobre la `BottomNav` (68 de alto a `max(inset inferior, 34)` del borde): el `Toast` queda 18 por encima y el `UndoToast` 10 (112 del borde en el Figma). Los cálculos están en `toastLayout.ts`, con sus pruebas.
- **Los 17 avisos del Figma son un solo componente.** Todos tienen la misma forma; cada pantalla pasa su ícono y su texto. Íconos que usa el Figma: `locate-fixed`, `users`, `download`, `phone`, `camera`, `file-text`, `id-card`, `route`, `check`, `bell`, `calendar`, `circle-check`, `megaphone`, `x`.

**Menú de ruta.**
- `ActionMenu` (molécula): menú con `options`, cada una con `icon`, `label` y `onPress`. Fondo `bg.surface`, sin fondo ni separadores entre opciones.
- `RouteMenuOverlay` (organismo): velo a pantalla completa (cubre también las barras del sistema en Android) con la tarjeta de la ruta y el menú. Props: `visible`, `tripCard` (por ejemplo un `TripCard`), `onClose`, `onFavorite`, `onReminder`, `onViewStops` y `onShare`. Tocar fuera de la tarjeta y del menú, o el botón atrás de Android, llama a `onClose`. Cada acción solo llama a su callback: quien usa el overlay decide si además lo cierra. Entra y sale con el fundido de `Modal`.
- Opciones, en el orden y con los textos del Figma: `star` «Marcar como favorita», `bell` «Crear recordatorio», `map-pin` «Ver paradas de la ruta», `navigation-2` «Compartir ruta».

**Medidas del Figma que se siguieron:**

| Componente | Medidas |
|---|---|
| `Toast` | 48 de alto con una línea; radio 18; relleno 16 a la izquierda, 18 a la derecha y 14 arriba y abajo; 12 entre ícono y texto; ícono de 20; texto blanco 15 semibold. |
| `UndoToast` | 345 × 84; radio 20; relleno 16; título 14 semibold y subtítulo 13 medium; botón «Deshacer» de 93 × 38 con radio 12; barra de 4 de alto y radio 2 que se vacía en 5 s. Colores: tokens del modo oscuro (`bg.surfaceAlt`, `text.primary`, `text.muted`, `brand.primary`, `brand.onPrimary`, `border.default`), iguales en los dos modos. |
| `RouteMenuOverlay` | Velo #001A57 al 45 % (`bg.scrim`); contenido centrado en vertical con margen 24 y 12 entre la tarjeta y el menú. |
| `ActionMenu` | 345 × 220; radio 20; relleno 6; opciones de 52 de alto, radio 14, relleno lateral 12, 12 entre ícono y texto, ícono de 20 con trazo 2 y texto 16 regular, en `text.primary`. |

### Desviaciones del Figma de USR-87

Cada una está comentada en su archivo:
- **`Toast`, ancho máximo y 2 líneas.** No pasa del ancho de la pantalla menos 40, y el texto largo pasa a 2 líneas: en el Figma «Documentos al día…» mide 396, más que la pantalla de 393.
- **`Toast`, valores sin token.** El fondo #0F1729 y los rellenos de 18 y 14 son constantes locales: el Figma los define sin token. El texto 15 semibold usa `bodyMedium` con la fuente semibold del tema, porque no hay un estilo exacto.
- **Sombras sin token.** `Toast`: 0, 8, desenfoque 24, negro al 25 %. `UndoToast`: 0, 10, desenfoque 24, #000D33 al 30 %. Son constantes locales.
- **Duración de 3 s y fundido de 150 ms** (adiciones): el Figma no los define. El `UndoToast` dura lo que su barra (5 s).
- **`BottomNav` con `elevation2`.** El prototipo aprobado la usa en todas las pantallas; la librería del Figma define `elevation3`. Se siguió el prototipo.
- **Menú en modo oscuro.** El Figma solo define el claro. El menú usa `bg.surface` y el velo `bg.scrim`, que cambian con el tema.
- **Menú en horizontal.** El Figma solo define vertical (345). La tarjeta y el menú no pasan de 480 y quedan centrados; si no caben en alto, se desplazan. Llevan 24 de relleno arriba y abajo para no quedar pegados a los bordes al desplazarse.

### Preguntas abiertas de USR-87

1. **Avisos sin `BottomNav`.** Los avisos siempre se colocan sobre la `BottomNav`, como en el Figma, también en pantallas que no la tienen (Detalle, Chat, conductor navegando). ¿Hace falta otra posición ahí?
2. **`Toast` en modo oscuro.** Su fondo es el color fijo del Figma (#0F1729), igual en los dos modos, y sobre el fondo oscuro de la app contrasta poco.
3. **`TripCard` en 360 de ancho.** En el menú de ruta, con 360 de ancho, el pie de la tarjeta pasa a 2 filas (comportamiento de USR-47).
4. **Tope de 480 repetido.** `organisms/` no importa de `templates/` (cada nivel usa solo los inferiores), así que `RouteMenuOverlay` repite el 480 de `CONTENT_MAX_WIDTH` en `routeMenuOverlayLayout.ts`.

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
- **Aviso "Using src/app as the root directory for Expo Router":** Expo lo muestra solo porque la carpeta se llama `app`. No se usa Expo Router; la navegación es React Navigation (ver [Raíz de la app y navegación](#raíz-de-la-app-y-navegación)).
- **Nombre de la app y de la mascota:** están en `shared/config/brand.js` (hoy "Ñan" y "Kuntur"); `app.config.ts` y la pantalla los leen de ahí. El nombre Ñan es provisional: en el Figma la página "Marca · Ñan" aún está vacía. `brand.js` es JavaScript a propósito: Expo carga `app.config.ts` con Node puro, que no entiende TypeScript ni los alias (`@shared/...`). Por eso `app.config.ts` lo importa con ruta relativa, y `brand.d.ts` le da los tipos al resto del código.
- **Imágenes de la marca:** `assets/nan-icon.png` (ícono Ñan, 960 × 960) y `assets/kuntur/` vienen exportadas del Figma. El ícono todavía no está configurado como ícono de la app. Las poses de Kuntur (`Kuntur/Pose`) no se exportaron: se exportarán cuando alguna pantalla las use.
- **Pruebas que importan `@shared/theme`:** fallan en Jest con "Cannot find module 'expo-asset'" (está solo dentro de `node_modules/expo/node_modules/`). Mientras tanto se usa `jest.mock('@shared/theme', ...)`, como en `tests/src/shared/ui/atoms/KunturAvatar.test.ts`. Queda pendiente para el equipo; no se arregló aquí.
