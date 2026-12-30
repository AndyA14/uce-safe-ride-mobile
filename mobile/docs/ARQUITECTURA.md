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
│   │   ├── StudentHomeTab.tsx      # Pestaña Inicio del estudiante: conecta riders, transit y tracking
│   │   ├── StudentMapTab.tsx       # Pestaña Mapa del estudiante: conecta tracking
│   │   ├── StudentRoutesRoute.tsx  # Rutas del estudiante (no es pestaña): conecta transit
│   │   ├── StudentRouteFiltersRoute.tsx # Filtrar rutas (no es pestaña): conecta transit
│   │   ├── routeFiltersNavigation.ts # Cómo vuelve Filtrar rutas con los filtros aplicados
│   │   ├── StudentRouteDetailRoute.tsx # Detalle de ruta (no es pestaña): conecta tracking
│   │   ├── StudentRouteStopsRoute.tsx # Paradas de la ruta (no es pestaña): conecta tracking
│   │   ├── StudentDriverProfileRoute.tsx # Perfil del conductor (no es pestaña): conecta tracking
│   │   ├── StudentRouteBusesRoute.tsx # Buses de la ruta (no es pestaña): conecta tracking
│   │   ├── studentLiveTripSource.ts # Viaje en vivo compartido entre Inicio, Mapa y las pantallas de una ruta
│   │   ├── TemporaryTabScreen.tsx  # TEMPORAL: pantalla de prueba de las demás pestañas
│   │   └── TemporaryMapModal.tsx   # TEMPORAL: mapa de prueba, se abre desde TemporaryTabScreen
│   └── session/
│       └── useSessionRole.tsx      # Rol de la sesión (TEMPORAL, con selector de prueba)
├── modules/                        # Ver "Módulos de `src/modules/`"
│   ├── riders/                     # Inicio del estudiante
│   ├── tracking/                   # Viaje en vivo, paradas de la ruta y zonas de riesgo
│   └── transit/                    # Paradas cercanas y rutas en servicio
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
        │   ├── MapView.tsx
        │   ├── BusMarker.tsx
        │   ├── StopMarker.tsx
        │   ├── UserDot.tsx
        │   ├── MapPoint.tsx             # Base de los marcadores (interno)
        │   ├── bottomNavTabs.ts
        │   ├── driverRating.ts
        │   ├── screenStateConfig.ts
        │   ├── organismLabels.ts
        │   ├── chartMath.ts
        │   ├── placesCarouselMath.ts
        │   ├── undoToastMath.ts
        │   ├── routeMenuOverlayLayout.ts
        │   ├── mapMath.ts
        │   ├── mapStyle.ts
        │   └── index.ts
        └── templates/
            ├── Screen.tsx               # Base: fondo, área segura y ancho máximo
            ├── DashboardTemplate.tsx    # Dashboard con hero
            ├── ListTemplate.tsx         # Lista con filtros
            ├── DetailTemplate.tsx       # Detalle / formulario
            ├── HeroDetailTemplate.tsx   # Detalle con un hero elástico arriba
            ├── MapListTemplate.tsx      # Mapa en tarjeta con una lista que cabe sin scroll
            ├── ProfileTemplate.tsx      # Perfil: tarjeta grande, bloques y acción, sin scroll si cabe
            ├── RowListTemplate.tsx      # Pocas filas altas con selector y leyenda, sin scroll si cabe
            ├── MessageTemplate.tsx      # Solo un aviso (vacío o error) bajo el TopBar
            ├── FormTemplate.tsx         # Formulario que se compacta para caber sin scroll
            ├── RechargeTemplate.tsx     # Recarga y saldo
            ├── ChatTemplate.tsx         # Chat del asistente
            ├── MapPanelTemplate.tsx     # Mapa + panel
            ├── BottomSheet.tsx          # Panel inferior de 3 alturas (interno)
            ├── TemplateBottomNav.tsx    # BottomNav fija abajo (interno)
            ├── LandscapeColumns.tsx     # Dos columnas en horizontal: controles y contenido (interno)
            ├── FadingScroll.tsx         # Bloques que solo se desplazan si no caben (interno)
            ├── useCanScroll.ts          # Si el contenido cabe o hay que desplazarlo (interno)
            ├── FadingList.tsx           # Lista de ListTemplate: solo se desplaza si no cabe
            ├── ScrollFade.tsx           # Desvanecido al final del scroll (interno)
            ├── screenLayout.ts          # Área segura, ancho del contenido y si algo no cabe
            ├── dashboardSpacing.ts      # Separación entre bloques de DashboardTemplate
            ├── heroDetailLayout.ts      # Alto del hero de HeroDetailTemplate
            ├── mapListLayout.ts         # Mapa, filas y separaciones de MapListTemplate
            ├── profileLayout.ts         # Espacios y densidades de ProfileTemplate
            ├── rowListLayout.ts         # Separaciones de RowListTemplate y lugar de la insignia
            ├── formSpacing.ts           # Cuánto se compacta FormTemplate y a dónde desplazar con el teclado
            ├── bottomSheetMath.ts       # Alturas y arrastre del panel
            ├── mapPanelLayout.ts        # Modo y ancho del panel según la forma
            ├── useMapPanelPadding.ts    # Cuánto mapa tapan los controles y el panel
            └── index.ts                 # API pública de las plantillas
```

Todos los módulos siguen esta estructura. Cada uno crea solo las carpetas que usa:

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
| `colors.ts` | Colores del Figma en modo claro y oscuro. El grupo `driverCard` en oscuro es adaptación propia. |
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
| `IconButton` | `surface`, `on-brand`, `primary`, `accent` | `icon`, `onPress`, `variant`, `size` (44 o 48), `accessibilityLabel` (obligatoria), `disabled` |
| `Badge` | Tonos `success`, `warning`, `danger`, `info`, `neutral`, `on-dark` | `label`, `tone`, `maxFontSizeMultiplier` |
| `RouteBadge` | Líneas `N`, `S`, `V`, `C` | `line`, `label`, `accessibilityLabel`, `maxFontSizeMultiplier` |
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
- `Badge` y `RouteBadge` aceptan `maxFontSizeMultiplier` (opcional, USR-88): cuánto puede crecer su texto con la letra grande del sistema. Sin él no hay tope. No está en el Figma; lo usa la fila superior de los paneles de Mapa en vivo, para que las insignias no le quiten ancho al título.

### Moléculas de `shared/ui/molecules/`

| Molécula | Variantes o estados | Props principales |
|---|---|---|
| `InputField` | Normal, enfocado y con error | `label`, `icon`, `helperText`, `error` y las de `TextInput` (menos `style` y `accessibilityLabel`) |
| `SearchBar` | Con o sin botón de filtros | `onPress`, `onFilterPress`, `filterAccessibilityLabel` y las de `TextInput` (menos `style`) |
| `ListItem` | Tocable, informativa o con interruptor | `icon`, `title`, `description`, `badge`, `badgePlacement`, `showChevron`, `onPress`, `accessibilityLabel`, `switchValue`, `onSwitchChange` |
| `StatTile` | Tonos `info`, `success`, `warning`, `danger` | `tone`, `icon`, `value`, `label` |
| `AlertCard` | Tonos `warning`, `success`, `danger`, `info` | `tone`, `title`, `description`, `icon` (`triangle-alert` por defecto) |
| `StopTimelineItem` | Estados `done`, `current`, `next`, `last` | `state`, `name`, `detail`, `time`, `minHeight`, `action` |
| `SegmentedControl` | 2 o más opciones | `options`, `value`, `onChange`, `maxFontSizeMultiplier` |
| `SlideToConfirm` | Acciones `start` y `end` | `action`, `onConfirm`, `disabled` |
| `PaymentOption` | Sin seleccionar y seleccionada | `title`, `description`, `icon`, `selected`, `onPress` |
| `ActionMenu` | Una sola (USR-87) | `options` (`icon`, `label`, `onPress` de cada opción) |

Todas se importan desde `@shared/ui/molecules`, no desde cada archivo:

```ts
import { InputField, ListItem } from '@shared/ui/molecules';
```

- `InputField`: el halo del enfoque usa el token `brand.primary18`. En el Figma es azul fijo al 15 %, que no se vería en modo oscuro.
- `SearchBar`: sin `onFilterPress` no se dibuja la burbuja de filtros. Con `onPress` (USR-88) la barra es un botón y no se escribe en ella: así el mapa abre la lista de rutas. No pone mayúscula inicial ni corrige lo que se escribe.
- `ListItem`: la insignia, el interruptor y la flecha son opcionales. Con interruptor no se permite `onPress`; lo controla el tipo de las props.
- `ListItem`: mide 66 de alto, como en el Figma: 10 de relleno arriba y abajo, burbuja de 44 y borde de 1. A los lados el relleno es 14. Si el texto ocupa más líneas, la fila crece. `paddingVertical` y `paddingHorizontal` (opcionales, USR-88) cambian el relleno: en Filtrar rutas y Buses de la ruta el Figma usa 14, y la fila mide 74 con textos de una línea. `badgePlacement='below'` (opcional, USR-88) pone la insignia bajo el texto; por defecto va a la derecha.
- `StatTile`: el ícono tiene un solo color por tono. En el Figma algunos trazos salen en `text.primary`.
- `StatTile`: la etiqueta lleva un ajuste para que Android no recorte las letras con trazo hacia abajo.
- `AlertCard`: el tono `danger` se expone como alerta accesible.
- `StopTimelineItem`: el alto mínimo es 64 (en el Figma es fijo). El estado `last` no dibuja la línea. `minHeight` (opcional, USR-88) cambia ese mínimo y `action` pone un botón pequeño bajo la hora; los usa Paradas de la ruta.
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
| Mapas | `MapView` | El mapa, con la ruta, las zonas de riesgo y los marcadores (USR-88). |
| | `BusMarker` | El bus en el mapa, con halo y triángulo de rumbo (USR-88). |
| | `StopMarker` | Una parada en el mapa: `default` o `mine`, la del estudiante (USR-88). |
| | `UserDot` | La ubicación del estudiante en el mapa (USR-88). |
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

**Lógica pura en archivos aparte.** Lo que no dibuja vive en archivos sin imports de `@shared/theme` ni de componentes, y no se exporta en `index.ts` (salvo `RISK_COLORS` y `RiskLevel`, de `mapMath.ts`):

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
| `mapMath.ts` | Vista del mapa, tramos de la ruta, colores de las zonas de riesgo y sombras de los marcadores. |
| `mapStyle.ts` | Estilo del mapa armado con los colores del tema (`colors.map`). |

Sus pruebas están en `tests/src/shared/ui/organisms/`, con la misma estructura que `src/`. La lógica va aparte porque las pruebas que importan `@shared/theme` fallan en Jest por `expo-asset` (ver Notas); si una prueba necesita el tema, usa `jest.mock('@shared/theme', ...)`. No hay librería para probar el dibujo de los componentes (ni `@testing-library/react-native` ni `react-test-renderer`), así que el aspecto se revisa en el teléfono.

**Huecos para contenido de fuera (slots) y decisiones:**
- `LiveBusHero` recibe el mapa como `children`. Si no llega, muestra un color liso `colors.map.land`. Con `onPress` (opcional, USR-88) toda la tarjeta es un botón; el mapa que se le pase no debe capturar los toques (`interactive={false}` en `MapView`).
- `DigitalCard` recibe el QR en la prop `qr`. Si no llega, muestra el ícono `qr-code`.
- `PlacesCarousel` muestra un recuadro neutro (`bg.surfaceAlt` con el ícono `map-pin`) si la parada no trae `image`.
- Los componentes de mapa se hicieron en USR-88 (ver [Mapas](#mapas)). Quedan pendientes de acordar con el equipo las librerías de QR y gráficas. Las gráficas de hoy son propias: `SensorTile` usa `react-native-svg` y `ChartCard` dibuja las barras con vistas.

- `TopBar` (`back`) acepta `action`, un botón a la derecha, `titleLines` para un título de 2 líneas y `titleMaxFontScale`, cuánto puede crecer con la letra grande del sistema (opcionales, USR-88). `IconButton` acepta `iconFill` para un ícono relleno, como la estrella de favorita.
- `TripCard` acepta `seatsLabel` (opcional, USR-88) para cambiar el texto de los asientos, por ejemplo «12/30 libres», y `etaUnit` para el texto bajo los minutos.
- `DriverCard` acepta `density` (opcional, USR-88), de 1 a 0: junta los espacios de la tarjeta, de 288 a 258 de alto con 2 líneas de detalle, sin tocar los textos ni la foto.

**Accesibilidad.** Cada organismo se anuncia como un solo elemento, con una frase armada en `organismLabels.ts`; las partes vacías se saltan. Por ejemplo:
- `TripCard`: "Ruta N1, Ruta Norte, A tiempo. De La Prensa a UCE · Ciudadela, en 6 minutos."
- `ChatBubble`: "Kuntur dice: ¿A dónde vas hoy?" (el nombre sale de `brand.mascotName`).

**Desviaciones del Figma** (cada una está comentada en su componente):
- Los anchos se adaptan al contenedor; el Figma usa anchos fijos (342, 358…).
- Lo tocable baja la opacidad a 0,85 al presionarlo (`TripCard`, `RouteCardCompact`, `PushNotification`, `PlacesCarousel`, `BottomNav`, `LiveBusHero`); el Figma no lo define.
- `TopBar`, `ScreenState` y `RouteCardCompact`: la campana, el botón y la estrella solo aparecen si hay qué hacer o mostrar.
- `ChartCard`: la barra más alta mide 98 (en el Figma 110, recortada por el área de 120). `deltaTone` permite mostrar una caída en otro color; en el Figma siempre es verde.
- `RouteCardCompact`: mide 230 de alto como mínimo; con letra grande crece. Con `compact` (opcional, USR-88) mide 140, para horizontal y 1:1.
- `TripCard`: en pantallas angostas los datos de salida, asientos y bus pasan a una segunda línea. Si el nombre de la ruta no cabe completo junto al estado, el estado también pasa a una segunda línea y la tarjeta crece 30 (USR-88). Para eso el grupo del nombre no lleva `flexShrink`: con un solo hijo que crece y se encoge, Yoga no mide su ancho y la fila no se parte.
- `DriverCard`: el desenfoque del brillo se imita con un degradado radial, y el nombre queda centrado si ocupa dos líneas. En oscuro (USR-88), que el Figma no define, el fondo y el avatar usan los azules de `colors.driverCard`, no los de la marca, que pasan por amarillo. Contraste mínimo: blanco 9,3:1 (6,6:1 en el detalle, al 80 %) y estrellas 5,8:1.
- `LiveBusHero`: la píldora y el panel quedan a 12 del borde derecho (9 en el Figma).
- `PushNotification`: el título se corta en 2 líneas y el cuerpo en 3.
- `ChatBubble`: la burbuja tiene un ancho máximo de 250/342 del contenedor (fijo de 250 en el Figma).
- `PlacesCarousel`: cada parada mide min(107, (ancho − 20) / 3), para que quepan 3 completas en pantallas angostas.
- `PermissionIllustration`: la opacidad de las sombras de "solicitar" y de la insignia es aproximada, porque el Figma no deja leerla.
- Textos en estilo `overline` (letra 13 con interlineado 12): `DigitalCard` y `NextStopBanner` llevan un ajuste por abajo y `PushNotification` uno por arriba (la tilde de "Ñan"), para que Android no los recorte.
- Los números sin token quedaron como constantes con nombre dentro de cada componente.

**Preguntas abiertas para el equipo:**
1. **Modo oscuro.** Allí `brand.primary` es amarillo (`#FFC400`), así que los degradados que lo usan pasan por amarillo. El prototipo solo muestra el modo claro: ¿qué se hace en oscuro?
   - `NextStopBanner`, `DigitalCard` y `PermissionIllustration` llevan texto o ícono blanco (`text.onBrand`) encima, con poco contraste.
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
- Respeta el área segura: arriba `max(inset, 54)` y abajo `max(inset, 34)`. Con `topPadding` (opcional) la plantilla pone otro margen superior; hoy lo usan `FormTemplate`, `MapListTemplate`, `ProfileTemplate` y `RowListTemplate` siempre; `DashboardTemplate` y `ListTemplate` en vertical y en horizontal (Dashboard, solo con `splitLandscape`); y `MessageTemplate` en horizontal. `bottomPadding` (opcional) hace lo mismo abajo; lo usan `MapListTemplate`, `ProfileTemplate` y `RowListTemplate`.
- En vertical el contenido ocupa todo el ancho. En 1:1 y 16:9 se centra con un ancho máximo de 480. Con `fullWidth` usa todo el ancho en cualquier forma; lo usan las plantillas de dos columnas.
- No aplica margen lateral: el `TopBar` ya trae 24 y cada plantilla pone el 24 a sus bloques.
- No desplaza: cada plantilla decide dónde va el scroll.

| Plantilla | Componente | Props (bloques) | Vertical y cuadrada | Horizontal | Pantallas del prototipo |
|---|---|---|---|---|---|
| Dashboard con hero | `DashboardTemplate` | `topBar`, `hero`, `notice` (opcional), `mainCard`, `bottomNav` | Una columna: `topBar`, zona central (hero, aviso y tarjeta) y `bottomNav` fija abajo. En vertical el `topBar` queda fijo y la zona central solo se desplaza si no cabe; en 1:1 el `topBar` se desplaza con el contenido. | `fullWidth`. Un solo scroll con el `topBar` arriba y dos columnas: hero y aviso a la izquierda, tarjeta a la derecha. `bottomNav` centrada con tope de 480. | Inicio del estudiante, turno del conductor, panel admin. |
| Lista con filtros | `ListTemplate` | `header`, `search`, `filters` (opcional), `list`, `bottomNav` | Título, buscador y filtros fijos arriba (en vertical, desde el área segura real + 8); la lista (`FadingList`) llega hasta la `bottomNav`, fija abajo, y solo se desplaza si no cabe. | `fullWidth`. Dos columnas: título, buscador y filtros con scroll a la izquierda, lista a la derecha. `bottomNav` como en Dashboard. | Rutas, horarios de conductores, mis viajes, usuarios, alertas, reportes de pasajeros, bitácora. |
| Detalle / formulario | `DetailTemplate` | `topBar`, `summary` (opcional), `content`, `action` | Una columna: `topBar`, zona central con scroll (resumen y contenido) y `action` fija abajo. | Igual que en vertical; el tope de 480 lo da `Screen`. | Login, registro, incidencia, reportar pasajero, cuenta suspendida, usuario. |
| Detalle con hero | `HeroDetailTemplate` (USR-88) | `hero`, `controls`, `blocks`, `action` | No usa `Screen`: el `hero` llega hasta el borde superior, con los `controls` encima a la misma altura que en `MapPanelTemplate`; debajo, los bloques y la `action` fija. El `hero` cede alto para que lo demás se vea completo. En 1:1 el `hero` ocupa todo el ancho y lo demás no pasa de 480. | `hero` a la izquierda, a todo el alto; a la derecha, una columna de 393 (sin pasar de la mitad) con los bloques desplazables y la `action` fija. | Detalle de ruta. |
| Mapa con lista | `MapListTemplate` (USR-88) | `topBar`, `map`, `selector`, `renderList`, `rowCount` | Una columna: `topBar`, el mapa en una tarjeta, el selector y la lista. Si falta alto ceden las separaciones, el mapa y las filas; si ni así cabe, se desplaza solo la lista. En 1:1, igual, con el tope de 480 de `Screen`. | `fullWidth`. Tarjeta del mapa a la izquierda; a la derecha, una columna de 345 con `topBar` y selector fijos y la lista desplazable. | Paradas de la ruta. |
| Perfil | `ProfileTemplate` (USR-88) | `topBar`, `renderCard`, `renderBlocks`, `cardSavings`, `blockSavings`, `action` | Una columna: `topBar`, tarjeta, bloques y `action` fija abajo. Si falta alto ceden los espacios, la tarjeta y los bloques; si ni así cabe, se desplaza el contenido. En 1:1, igual, sin pasar de 345 de ancho. | `fullWidth`. Tarjeta a la izquierda; a la derecha, `topBar` y `action` fijas y los bloques desplazables. Ninguna columna pasa de 345. | Perfil del conductor. |
| Filas con leyenda | `RowListTemplate` (USR-88) | `topBar`, `topBarMinWidth`, `selector`, `renderRows`, `renderLegend` | Una columna: `topBar`, selector, filas y leyenda. En filas de menos de 342 la insignia va bajo el texto. Si falta alto ceden las separaciones y la leyenda; si ni así cabe, se desplaza solo la lista. En 1:1, igual, con filas de 345 como máximo. | `fullWidth`. `topBar` y selector fijos, en una fila si caben sin partir sus textos; debajo, filas en dos columnas de 345 como máximo y la leyenda, con scroll. | Buses de la ruta. |
| Solo un aviso | `MessageTemplate` (USR-88) | `topBar`, `message` | `topBar` fijo y el aviso debajo, colocado como en `DetailTemplate`. Si no cabe, se desplaza con el desvanecido. | Igual, con el tope de 480 de `Screen`; empieza justo bajo la barra de estado. | Detalle, Paradas y Buses de una ruta sin datos, y conductor sin perfil. |
| Formulario que cabe sin scroll | `FormTemplate` (USR-88) | `topBar`, `renderBlocks`, `blockSavings`, `action` | Una columna: `topBar` (desde el área segura real + 8), bloques y `action` fija abajo. Los espacios se compactan si falta alto; el centro solo se desplaza si ni así cabe. | Igual, con el tope de 480 de `Screen`, pero el `topBar` se desplaza con el contenido. | Filtrar rutas. |
| Recarga y saldo | `RechargeTemplate` | `topBar`, `balance`, `content`, `notice` (opcional), `action` (opcional) | Una columna: `topBar` con margen de 24, zona central con scroll (saldo, contenido y aviso) y `action` fija abajo si llega. | Igual que en vertical; el tope de 480 lo da `Screen`. | Mi saldo, recargar saldo, reservar con saldo, recarga en efectivo, ingresos del conductor. |
| Chat del asistente | `ChatTemplate` | `topBar`, `context` (opcional), `conversation`, `quickReplies` (opcional), `input` | Una columna: `topBar`, contexto, conversación (ocupa el resto), respuestas rápidas e `input` fijo abajo. | `fullWidth`. Dos columnas: `topBar`, contexto y respuestas rápidas con scroll a la izquierda; conversación e `input` a la derecha. | Asistente de rutas, ayuda y soporte. |
| Mapa + panel | `MapPanelTemplate` | `map`, `controls`, `sheet`, `bottomNav` (opcional) y las opcionales de [Panel inferior](#panel-inferior-bottomsheet) | No usa `Screen`: mapa a pantalla completa, controles flotantes arriba y panel abajo. En vertical el panel se arrastra entre 3 alturas; en 1:1 queda fijo en la mitad inferior, con controles y `bottomNav` centrados con tope de 480. La `bottomNav` flota encima del panel. | Mapa a la izquierda y panel a la derecha a todo el alto, de 393 de ancho sin pasar de la mitad de la pantalla. Controles solo sobre el mapa; `bottomNav` dentro de la columna del panel. | Mapa en vivo, zonas de riesgo, flota, navegación del conductor (sin `bottomNav`), nueva ruta. |

**`splitLandscape`** (opcional en `DashboardTemplate`, USR-88): en horizontal, `topBar` y `hero` van fijos en la columna izquierda y el resto se desplaza en la derecha, como en `ListTemplate` (las dos usan `LandscapeColumns`). El contenido empieza justo bajo la barra de estado, la columna derecha mide 345 como máximo y quedan al menos 12 sobre la `BottomNav`. Lo usa «Para ti»; Inicio no.

Todas se importan desde `@shared/ui/templates`, no desde cada archivo:

```ts
import { DashboardTemplate, Screen } from '@shared/ui/templates';
```

#### `DashboardTemplate` en detalle

El Figma muestra Inicio completa, sin desplazarse (393 × 852). Para que también quepa en un Android de 360 × 800 (USR-88), en vertical:
- **Margen superior.** Es el área segura real más 8 (`getSafeTop`), no el mínimo de 54: los 54 del Figma incluyen la barra de estado del iPhone.
- **Separación adaptativa** (`getDashboardSpacing`). La plantilla mide cada bloque y el alto disponible. Si con la separación del Figma (16) quedan al menos 16 sobre la `BottomNav`, no cambia nada. Si no, todas las separaciones bajan a 10.
- **Scroll solo si hace falta.** Si ni con 10 cabe (pantallas más bajas o letra grande), el contenido se desplaza, la separación vuelve a 16 y aparece el desvanecido de `ScrollFade` sobre la `BottomNav`. Al llegar al final, el último bloque se ve entero.
- **`mainCard` con varios bloques.** Se pasa como un arreglo con `key`, para que la plantilla ponga también la separación entre ellos.

Cuentas de Inicio, cuyos bloques suman 530 (hero 232, paradas 156 y accesos 142):

| Pantalla | Áreas seguras (arriba y abajo) | Alto disponible | Separación | Aire sobre la `BottomNav` |
|---|---|---|---|---|
| 360 × 800, 3 botones | 24 y 48 | 584 | 10 | 24 |
| 393 × 852 | 59 y 34 | 615 | 16 | 37 |

En horizontal y 1:1, que el Figma no define, el `topBar` se desplaza con el contenido para ganar alto, la separación es siempre 16 y el margen superior sigue siendo el de `Screen`. En horizontal se suma el área segura de los lados (botones del sistema o cámara).

#### `FormTemplate` en detalle

- **Densidad.** Va de 1 (espacios del Figma) a 0 (los mínimos) y la calcula `getFormDensity` con las medidas reales: usa la mayor con la que todo cabe. `renderBlocks(density)` baja los espacios de adentro en la misma proporción y `blockSavings` dice cuánto alto ahorran en total. Los rellenos a los lados no deben depender de la densidad: cambiarían las líneas de los textos y la medida no se estabilizaría.
- **Teclado.** `KeyboardAvoidingView` deja la acción 8 encima del teclado y, si el campo en foco queda tapado, el centro se desplaza hasta él. La densidad no cambia al abrirlo.

Cuentas de Filtrar rutas. El `TopBar` (64) y el botón (56) no cuentan en el alto disponible:

| Pantalla | Áreas seguras (arriba y abajo) | Alto disponible | Con los espacios del Figma | Con los mínimos | Resultado |
|---|---|---|---|---|---|
| 360 × 800, 3 botones | 34 y 48 | 590 | 654 | 576 | Cabe; con los mínimos sobrarían 14 |
| 393 × 852 | 59 y 34 | 631 | 644 | 566 | Cabe, casi con los del Figma |
| 600 × 600 | 34 y 48 | 390 | 630 | 552 | Se desplaza |
| 802 × 360 | 34 y 0 | 236 | 694 | 616 | Se desplaza (incluye el `TopBar`) |

#### `HeroDetailTemplate` en detalle

La plantilla mide la pantalla, cada bloque y la acción. Si falta alto (`getHeroDetailLayout`), primero bajan las separaciones, de 18 a 12, y después el hero, de 300 a 180. Si ni así cabe (letra grande), se desplaza solo el centro, con el desvanecido. El hero no pasa de 300: en pantallas altas, lo que sobra queda sobre la acción.

Cuentas de Detalle de ruta: encabezado 92, 5 paradas de 64 (320) y botón 56 suman 468. Se resta 1 por el redondeo a píxeles.

| Pantalla | Áreas seguras (arriba y abajo) | Mapa | Separaciones |
|---|---|---|---|
| 360 × 800, 3 botones | 34 y 48 | 247 | 12 |
| 393 × 852 | 59 y 34 | 300 | 16,3 |
| 393 × 852, 3 botones | 34 y 48 | 299 | 12 |
| 600 × 600 | 34 y 48 | 180 | 12 (se desplaza) |

#### `MapListTemplate` en detalle

`getMapListLayout` recibe el alto de la pantalla sin las áreas seguras. Si alcanza, usa las medidas del Figma. Si no, ceden en este orden: separaciones (de 14 a 10), mapa (de 150 a 110) y filas (de 64 a 54). La última fila solo cuenta su texto (20), porque no tiene línea debajo. La lista deja 12 de aire sobre el área segura.

Cuentas de Paradas de la ruta, con 8 paradas. Con las medidas del Figma hacen falta 784 (772 y los 12 de aire); con los mínimos, 662. Se resta 1 por el redondeo a píxeles.

| Pantalla | Áreas seguras (arriba y abajo) | Alto disponible | Separaciones | Mapa | Filas |
|---|---|---|---|---|---|
| 393 × 852, márgenes del Figma | 54 y 24 (con el aire) | 786 | 14 | 150 | 64 |
| 393 × 852, gestos | 24 y 24 | 796 | 14 | 150 | 64 |
| 393 × 852, 3 botones | 34 y 48 | 762 | 10 | 139 | 64 |
| 393 × 852, iPhone | 59 y 34 | 751 | 10 | 128 | 64 |
| 360 × 800, 3 botones | 34 y 48 | 710 | 10 | 110 | 60,7 |
| 600 × 600 | 34 y 48 | 510 | 10 | 110 | 54 (se desplaza) |

En horizontal las filas miden 64 y la lista se desplaza: en 802 × 360, con 34 de barra de estado, le quedan 194 de alto.

#### `ProfileTemplate` en detalle

La plantilla mide el contenido y el alto entre la barra y la acción. Si no alcanza (`getProfileLayout`), ceden en este orden: el aire sobre la acción (de 48 a 12), las 5 separaciones (de 8 a 4), la tarjeta (de 288 a 258) y la reseña (de 84 a 72). Bajo la acción quedan 34, como en el Figma, o 8 sobre la barra del sistema si es más alta.

Cuentas de Perfil del conductor. En 393 de ancho el contenido mide 596; en 360, 616, porque los datos del viaje ocupan 2 líneas. Se resta 1 por el redondeo a píxeles.

| Pantalla | Áreas seguras (arriba y abajo) | Alto disponible | Aire sobre la acción | Separaciones | Tarjeta | Reseña |
|---|---|---|---|---|---|---|
| 393 × 852, márgenes del Figma | 54 y 34 | 644 | 48 | 8 | 288 | 84 |
| 393 × 852, 3 botones | 34 y 48 | 634 | 37 | 8 | 288 | 84 |
| 393 × 852, iPhone | 59 y 34 | 623 | 26 | 8 | 288 | 84 |
| 360 × 800, 3 botones | 34 y 48 | 582 | 12 | 4 | 261 | 84 |
| 600 × 600 | 34 y 48 | 382 | 12 | 4 | 258 | 72 (se desplaza) |

En horizontal nada se compacta: en 802 × 360, con 34 de barra de estado, la tarjeta (288) cabe entera en su columna de 314 y los bloques se desplazan en 186.

La sombra de la tarjeta (`elevation3`) sobresale 48 y un scroll la cortaría. `FadingScroll` con `hasLargeShadow` da ese sitio a los lados y, mientras todo cabe, no recorta. Si el contenido se desplaza (1:1), arriba la sombra se corta en el borde del scroll.

#### `RowListTemplate` en detalle

**Insignia.** Depende solo del ancho de la fila (`getBadgePlacement`), no del alto que sobre. Con 342 o más (pantallas desde 390) va a la derecha, como en el Figma. Con menos va siempre bajo la descripción: a la derecha dejaría al texto unos 90 en una pantalla de 360, y el título se partiría en 3 líneas.

**Alto.** Mide las filas y la leyenda. Si no alcanza (`getRowListLayout`), ceden en este orden: las 3 separaciones entre bloques (de 14 a 10), las separaciones entre filas (de 10 a 8) y el relleno de la leyenda (de 12 a 10). Si ni así cabe, se desplaza solo la lista, con la barra, el selector y la leyenda fijos. Deja 12 de aire sobre el área segura.

Cuentas de Buses de la ruta, con los anchos de texto medidos en la fuente Inter:

| Ancho de fila | Insignia | Filas | Total sin áreas seguras |
|---|---|---|---|
| 345 (Figma) | a la derecha | 120, 104, 104 y 84 | 652 |
| 312 (360 de pantalla) | debajo | 114, 114, 98 y 84 (la última no tiene insignia) | 650 |

| Pantalla | Áreas seguras (arriba y abajo) | Alto disponible | Resultado |
|---|---|---|---|
| 393 × 852, 3 botones | 34 y 48 | 750 | Figma exacto |
| 393 × 852, iPhone | 59 y 34 | 739 | Figma exacto |
| 360 × 800, gestos | 24 y 24 | 732 | separaciones del Figma |
| 360 × 800, 3 botones | 34 y 48 | 698 | separaciones del Figma; sobran 48 |
| 360 × 740, 3 botones | 34 y 48 | 638 | separaciones de 10 y 9,7 |
| 600 × 600 | 34 y 48 | 498 | mínimos (se desplaza) |

Las filas y la leyenda no se dibujan hasta tener sus medidas, para que no se vea el acomodo. Vale la lista más alta de las que se han visto, así que la barra y el selector no se mueven al cambiar de sentido.

**Horizontal.** Las filas van de dos en dos con un ancho máximo de 345, y la leyenda al final del scroll. La barra y el selector quedan fijos arriba, con el título y cada segmento en una sola línea. «Ruta Norte · buses» mide 190 y su barra pide 318 (`topBarMinWidth`); «Vuelta · desde la UCE» mide 145 y el selector va con los 345 del Figma (166,5 por segmento). Con la separación hacen falta 673 (`getRowListColumns`): si los hay, comparten una fila; si no, el selector baja a otra, a 10 de la barra.

| Pantalla (barra de estado de 34) | Ancho útil | Cabecera | Columnas | Alto para la lista |
|---|---|---|---|---|
| 802 × 360, botones a un lado | 706 | una fila | 345 | 252 |
| 802 × 360, botones a un lado y cámara (34) al otro | 672 | dos filas | 331, insignia debajo | 194 |
| 640 × 360, botones a un lado | 544 | dos filas | 267, insignia debajo | 194 |

En 600 × 600 se usa la columna de 345, así que el título y los segmentos tampoco se parten. En Buses de la ruta esos textos no crecen con la letra grande del sistema (`titleMaxFontScale` del `TopBar` y `maxFontSizeMultiplier` del `SegmentedControl`): en 360 de ancho solo sobran 10 y 5.

#### Panel inferior (`BottomSheet`)

Es propio, hecho con `PanResponder` y `Animated`, sin dependencias nuevas.
- Tiene 3 alturas: 174 (colapsado), 352 (medio, la inicial) y 584 (expandido). Ninguna pasa de la altura máxima que le da la plantilla.
- Se arrastra solo desde el grabber. Al soltar, va a la altura más cercana a donde llegaría en 150 ms a la velocidad del dedo, con una animación de 220 ms.
- Si cambian la altura máxima o las alturas (por ejemplo, al girar) y la actual queda fuera, vuelve a la más cercana. Al cambiar de modo, `MapPanelTemplate` lo vuelve a montar en su altura inicial.
- El contenido va dentro de un `ScrollView` que termina encima de la `BottomNav`, con el desvanecido de `ScrollFade`.
- En horizontal y 1:1 suma el área segura de los lados.

`MapPanelTemplate` le pasa estas props, todas opcionales. Salvo `initialSnapIndex`, son de USR-88:

| Prop | Para qué sirve |
|---|---|
| `initialSnapIndex` | Altura inicial, como índice de las alturas. Por defecto, la media. |
| `sheetPeek` | Inicio del panel, encima de `sheet`: lo único que se ve en la altura mínima. `sheet` aparece con fundido al subir. |
| `sheetBanner` | Aviso encima de `sheetPeek`. Se pasa siempre, también cerrado, para animar el cierre. No se ve en la altura mínima. |
| `isBannerVisible` | Abre o cierra `sheetBanner`. Por defecto `false`. |
| `midHeight` | Altura media distinta de 352, por ejemplo cuando el aviso ocupa espacio. No aplica en horizontal ni en 1:1. |
| `snapIndex` | Altura pedida desde afuera: el panel va a ella cuando cambia y después se puede arrastrar igual. |
| `onCollapse` | Se llama cuando la persona baja el panel a la altura mínima; en horizontal y 1:1, al arrastrar el grabber. Debe ser estable (`useCallback`). |

`useMapPanelPadding(midHeight?)` devuelve cuánto mapa tapan los controles y el panel en su altura inicial. Se pasa a `viewPadding` de `MapView` para encuadrar la ruta en la parte libre.

**Piezas internas.** No se exportan en `index.ts`:

| Archivo | Qué contiene |
|---|---|
| `BottomSheet.tsx` | El panel inferior de `MapPanelTemplate`. |
| `TemplateBottomNav.tsx` | Coloca la `BottomNav` fija abajo en Dashboard y Lista. |
| `LandscapeColumns.tsx` | Las dos columnas en horizontal de `ListTemplate` y de `DashboardTemplate` con `splitLandscape`. |
| `FadingScroll.tsx` | Bloques que solo se desplazan, con desvanecido, si no caben. Lo usan Dashboard, Detalle con hero, Mapa con lista, Perfil, Filas con leyenda y Solo un aviso. |
| `useCanScroll.ts` | Mide si el contenido cabe, para `FadingScroll` y `FadingList`. |
| `ScrollFade.tsx` | Desvanecido al final de lo que se desplaza, en `BottomSheet`, `DashboardTemplate`, `FormTemplate`, `FadingList` y `FadingScroll`. Mide lo mismo que el espacio final, así que al llegar al final no tapa nada. |
| `screenLayout.ts` | Área segura y ancho del contenido de `Screen`, márgenes superiores según el área segura real (`getSafeTop` y, en horizontal, `getLandscapeTop`) y si el contenido no cabe (`hasHiddenContent`). |
| `dashboardSpacing.ts` | Separación entre los bloques de `DashboardTemplate` y si hay que desplazar. |
| `heroDetailLayout.ts` | Alto del hero y separaciones de `HeroDetailTemplate`, y ancho de su columna en horizontal. |
| `mapListLayout.ts` | Separaciones, alto del mapa y alto de las filas de `MapListTemplate`. |
| `profileLayout.ts` | Espacios y densidades de `ProfileTemplate`, y margen bajo su acción. |
| `rowListLayout.ts` | Separaciones y leyenda de `RowListTemplate`, lugar de la insignia y ancho de sus columnas en horizontal. |
| `formSpacing.ts` | Espacios y densidad de `FormTemplate`, alto sin contar el teclado y a dónde desplazar para ver un campo. |
| `bottomSheetMath.ts` | Alturas del panel, a cuál ir al soltar y límites del arrastre. |
| `mapPanelLayout.ts` | Modo, alturas y ancho del panel según la forma de la pantalla, y cuánto mapa queda tapado. |

Los nueve archivos `.ts` de cálculos (todos los de la tabla menos `useCanScroll.ts`, que es un hook) son lógica pura, sin imports de `react-native` ni de `@shared/theme`, y sus pruebas están en `tests/src/shared/ui/templates/`.

**Medidas del prototipo aprobado:**
- Margen lateral de 24.
- Primer bloque a 54 del borde superior y 34 abajo. En vertical, `DashboardTemplate`, `ListTemplate` y las plantillas de USR-88 con `Screen` (menos `MessageTemplate`) usan el área segura real más 8.
- Controles del mapa a 59 del borde superior.
- Separación entre bloques: 16 en Dashboard (10 si falta alto), Lista y Detalle; 18 en Recarga; 14 en Chat.
- Radio de 32 en las esquinas superiores del panel.

**Uso:**
- `SafeAreaProvider` (de `react-native-safe-area-context`) debe envolver la raíz de la app. En `AppRoot` va por fuera de `ThemeProvider`.
- El bloque `map` de `MapPanelTemplate` debe llenar su contenedor (`flex: 1` o `StyleSheet.absoluteFill`).
- La `list` de `ListTemplate` y la `conversation` de `ChatTemplate` deben ser un `FlatList` o `ScrollView` propio: la plantilla no los envuelve en un `ScrollView`. Para `ListTemplate` está `FadingList`, que solo se desplaza si no cabe.

#### Desviaciones del Figma de USR-48

Cada una está comentada en su archivo con "No está en el Figma":
- **Tope de 480 en 1:1 y 16:9.** El contenido estirado a todo el ancho se vería mal.
- **`fullWidth` y dos columnas en horizontal** en Dashboard, Lista y Chat. Con el tope de 480 no caben dos columnas. En Chat cambia lo que decía Jira (contenido centrado): en una sola columna la conversación se quedaba sin altura con el teléfono girado.
- **Mapa + panel en horizontal y en 1:1.** En horizontal, el mapa va a la izquierda y el panel a la derecha, de 393 sin pasar de la mitad de la pantalla. En 1:1, el panel queda fijo en la mitad inferior. En los dos casos el panel tiene una sola altura y no se arrastra.
- **Las 3 alturas del panel.** El prototipo usa 174, 352, 445, 465 y 584; se acordaron 174, 352 y 584.
- **Scroll de la zona central** en las plantillas, para que la barra o la acción queden fijas aunque el contenido no quepa. Desde USR-88, en Dashboard vertical solo aparece si hace falta. **Scroll del contenido del panel**, porque en horizontal no cabe.
- **`keyboardShouldPersistTaps="handled"`** en Detalle y Recarga: tocar el botón con el teclado abierto no necesita dos toques.
- **`KeyboardAvoidingView` en Chat**: sin él, el teclado tapa el `ChatInput`.
- **`BottomNav` centrada con tope de 480 en horizontal**, para que no se estire a todo el ancho.
- **Controles del mapa a 59** frente al 54 del esquema de Plantillas: el prototipo usa 59.
- **Relleno inferior del panel.** Con `BottomNav` es 68 (su alto) + el margen inferior + 16; el prototipo usa de 108 a 123, no un valor único. Sin `BottomNav` es el margen inferior.
- **Acción opcional en Recarga**: Mi saldo no tiene botón.

#### Preguntas abiertas de USR-48

1. **Margen del `TopBar`.** Queda a 48 del borde en Mi saldo, Recargar saldo, Reservar con saldo y Recarga en efectivo (una instancia de 345 dentro de márgenes de 24), pero a 24 en Asistente de rutas (a todo el ancho). Es una inconsistencia del propio prototipo; se replicó cada una.
2. **Horizontal y 1:1.** El Figma no los define. En horizontal, el margen superior de 54 desperdicia espacio (el teléfono de lado mide unos 360 de alto); se podría usar solo el área segura. Desde USR-88, en Dashboard el `topBar` se desplaza con el contenido para ganar alto, pero el margen de 54 sigue (salvo con `splitLandscape`); se revisa en USR-98. Lista y las plantillas nuevas de USR-88 ya empiezan justo bajo la barra de estado.
3. **1:1 sin probar en dispositivo.** No se alcanza girando un teléfono; está cubierta por los tests de la lógica.
4. **Navegación de 3 botones de Android.** El área segura inferior (unos 44) es mayor que los 34 del Figma, así que la `BottomNav` queda justo sobre la barra.
5. **Panel en la altura baja (resuelto en USR-88).** Con `BottomNav`, en 174 casi todo el contenido del panel quedaba detrás de la nav. Con `sheetPeek` solo se ve la fila superior y el resto se oculta.
6. **Contenido real.** Las pantallas nuevas deben usar el contenido real del Figma; las pruebas se hicieron con una pantalla temporal que no se commiteó.

## Mapas

**Librería: `react-native-maps` 1.29.11.** El proyecto se prueba con Expo Go, como pide el profesor, y esta librería viene incluida en Expo Go.
- En Expo Go no necesita clave de Google Maps. La clave hará falta al compilar la app para las tiendas.
- Se descartó `expo-maps` porque necesita una compilación de desarrollo: no funciona en Expo Go.

**Organismos** (en `@shared/ui/organisms`). Los marcadores van como `children` de `MapView`:

| Organismo | Props principales |
|---|---|
| `MapView` | `coordinates` (encuadra la vista para que se vean todas) o `initialRegion` (vista exacta), `viewPadding`, `interactive`, `route` (`coordinates` y `doneCount`), `riskZones` y `ref` con `centerOn(coordinate)` |
| `BusMarker` | `coordinate`, `heading` (sin él no se dibuja el triángulo), `size` (72 por defecto; la flota del Figma usa 56) |
| `StopMarker` | `coordinate`, `type` (`default` o `mine`) |
| `UserDot` | `coordinate` |

```tsx
<MapView coordinates={path} route={{ coordinates: path, doneCount: 3 }}>
  <StopMarker coordinate={stop} type="mine" />
  <BusMarker coordinate={bus} heading={174} />
</MapView>
```

- `MapView` llena su contenedor. Con `interactive={false}` no se mueve y los toques pasan a lo que haya detrás.
- `viewPadding` es lo que tapan otros elementos: `top` y `bottom`, y `left` y `right` si hace falta.
- `route` separa el tramo recorrido (gris) del pendiente (color de la ruta), con un borde blanco.
- `riskZones` dibuja un círculo por zona, con el color de su nivel: `RISK_COLORS`, con relleno al 24 % y borde al 70 %.
- `MapPoint` es la base interna de los tres marcadores: centra el dibujo en la coordenada y evita que Android lo redibuje sin necesidad.

**Estilo claro y oscuro.** `buildMapStyle` (`mapStyle.ts`) arma el estilo de Google Maps con los tokens `colors.map` del modo actual y oculta los puntos de interés y el transporte. En iOS con Expo Go el mapa es de Apple e ignora ese estilo: solo cambia entre claro y oscuro, sin puntos de interés.

### Desviaciones del Figma de USR-88

Cada una está comentada en su archivo.

**Mapa y marcadores:**
- **Mapa real.** No dibuja las etiquetas «Av. América» ni «Parque El Ejido» del dibujo: Google decide qué calles nombra según el zoom.
- **Colores del mapa.** Google no tiene la categoría «manzana»: ese color se aplica a lo construido. El Figma no dice qué vías son mayores: su color se aplica a autopistas y avenidas.
- **Sin girar ni inclinar**, para que el triángulo de rumbo siempre se lea con el norte arriba.
- **Orden y aire.** El Figma no define qué marcador va encima (el bus, luego el usuario y luego las paradas) ni el margen alrededor de la ruta.
- **Zonas de riesgo como círculos**, igual que en el backend; en el Figma son elipses.

**Mapa en vivo:**
- **Capa de zonas.** La enciende el botón de capas y empieza apagada.
- **Aviso de zona alta.** Va debajo del grabber del panel; en el Figma, encima. En modo oscuro usa los tokens de peligro del tema, porque el Figma solo define el claro.
- **Panel de paradas.** Se vuelve al de llegada al bajar el panel a la altura mínima (en horizontal y 1:1, al arrastrar el grabber); el Figma no lo define.
- **Título del panel.** Se reduce si no cabe, por ejemplo en 360 de ancho.
- **Buscador.** Es un botón que abre Rutas en «Para ti». En el Figma su burbuja de filtros no tiene destino propio; aquí abre Filtrar rutas, por coherencia con «Todas activas».

**Inicio:**
- **Saludo según la hora.** El Figma solo trae «Buenos días». «Buenas tardes» (de 12 a 18 h) y «Buenas noches» (de 19 a 4 h) son decisión propia.
- **Título.** Se encoge antes de cortarse en pantallas angostas o con letra grande.
- **Punto de notificaciones.** Va sujeto a la esquina del botón y sobresale 2; en el Figma flota aparte.
- **Tarjeta del bus.** Usa el mapa real en vez de una imagen, con el bus en 56 para que no tape la ruta. Al tocarla se abre la pestaña Mapa; el Figma no define el toque.
- **Sin acción.** Los botones de seguridad y notificaciones y el asistente de rutas son de USR-91; los horarios de conductores, de USR-89.

**Rutas · Todas activas:**
- **Margen superior.** En vertical usa el área segura real + 8, no los 54 del Figma, y la lista llega hasta la `BottomNav`. Sin eso, las 2 tarjetas no caben en 360 × 800 con barra de 3 botones (a ese ancho, los datos de Ruta Norte ocupan 2 líneas).
- **Foto.** Es un recuadro neutro. En horizontal mide 40 de alto y no 64, para que la primera tarjeta se vea completa.
- **Horizontal.** Los controles van a la izquierda y la lista, de 345 como máximo, a la derecha; están separadas 24. El título empieza justo bajo la barra de estado.
- **Vacío, sin resultados, carga y error.** El Figma no los define para esta pantalla. La carga deja el espacio vacío.
- **Filtros.** La burbuja abre Filtrar rutas. Con filtros aplicados se ven solo las rutas que coinciden, pero el título sigue contando todas y nada en pantalla avisa que hay filtros: el Figma no define ese indicador. El lector de pantalla sí lo dice.

**Rutas · Para ti:**
- **Horizontal.** A la izquierda, título, botón y segmentado; a la derecha, las dos secciones apiladas (`DashboardTemplate` con `splitLandscape`). En un teléfono de 802 × 360 con 34 de barra de estado hay 224 de alto y las secciones miden 342, así que se desplazan.
- **Tarjetas compactas en horizontal y 1:1.** `RouteCardCompact` con `compact` mide 140 en vez de 230: se quita el hueco de su fila superior. En 1:1 (600 × 600) hay 444 de alto: con las de 230 todo mide 562 y con las compactas, 472.
- **Carrusel.** En vertical llega hasta el borde de la pantalla, como en el Figma; en 1:1, hasta el ancho máximo de 480; en horizontal se corta dentro de su columna, con un desvanecimiento a la derecha si se desliza.
- **Márgenes.** Los de `DashboardTemplate`: el título empieza en el área segura real + 8 y, si falta alto, las separaciones se compactan.
- **Códigos de ruta.** El Figma pone «N1» en las tres rutas, por error de copia. Aquí son N1, S1 y V1; V1 es inventado.
- **Vacío, carga y error.** El Figma no los define. Una sección sin datos no se muestra; si faltan las dos, el aviso lleva a «Todas activas».
- **Toques.** La primera tarjeta (Ruta Norte) abre Paradas de la ruta y las demás, Detalle de ruta, como en el Figma. El botón del asistente no tiene acción.

**Filtrar rutas:**
- **Cantidad.** Con los valores iniciales del Figma coincide 1 ruta y no 2: el origen es Carcelén y Ruta Sur sale de Quitumbe. El botón muestra la cantidad real.
- **Textos del botón.** «Ver 1 ruta que coincide», «No hay rutas que coincidan» (deshabilitado) y «Ver rutas que coinciden» (cargando o con error) son propios.
- **Alto.** Usa `FormTemplate`: margen superior de área segura + 8 y espacios que se compactan. En 360 de ancho, además, los chips van separados 4 y no 8, las filas tienen 12 a los lados y no 14, y la descripción de «Accesible» ocupa 2 líneas.
- **Campos.** Ninguno empieza con foco. El origen usa el color de texto normal; en el Figma, el de un campo sin llenar.
- **Horario.** Tocar el elegido lo quita. Mañana es antes de las 12:00, tarde de 12:00 a 18:59 y noche desde las 19:00: reglas propias.
- **Origen y destino.** Reglas propias: se comparan por palabras, sin acentos ni mayúsculas; lo que va después de una coma se ignora (la ciudad) y la parada de la UCE también se encuentra por sus facultades. Cambiar entre Ida y Vuelta no los intercambia.
- **Quitar los filtros.** El Figma no tiene un botón para hacerlo. Se quitan al salir de Rutas y volver a entrar.
- **Horizontal y 1:1.** El Figma no los define: una columna de 480 como máximo, con el centro desplazable.

**Detalle de ruta:**
- **Mapa.** Es el real y no se mueve al tocarlo: sus gestos no compiten con el desplazamiento de la pantalla. Se encuadra toda la ruta; en el Figma solo se ve un tramo. El bus mide 56 y no 72, para no taparla. Las esquinas de abajo tienen radio 32, como en el Figma, y pueden rozar el logo de Google.
- **Alto.** El mapa cede alto (`HeroDetailTemplate`): 247 en 360 × 800. Los botones van a 59 del borde, como en Mapa en vivo, y no a 54.
- **Estado.** El Figma solo muestra «En curso» en Detalle y «En ruta» en Perfil. «Programado», «Finalizado» y «Cancelado» son textos propios; «Casi lleno» y «En la UCE» son del backend, con tono propio. Con los datos de ejemplo no se ven.
- **Título.** La flecha «→» no existe en Atkinson Hyperlegible Next: la dibuja la fuente del sistema.
- **Rutas sin detalle.** El Figma solo define el de Ruta Norte. Ruta Sur y Ruta Valles abren la pantalla con el aviso «Detalle no disponible», con textos propios, para no mostrar el bus de otra ruta. Si el aviso no cabe (horizontal), se desplaza y el botón de volver queda fijo (`MessageTemplate`).
- **Menú.** «Ver paradas de la ruta» abre esa pantalla. Las otras tres acciones solo lo cierran, porque todavía no existen. La tarjeta usa los datos de este viaje, no los del Figma (28/40 asientos).
- **Horizontal y 1:1.** El Figma no los define: ver `HeroDetailTemplate`.
- **Toques.** Los datos del encabezado abren Perfil del conductor y el recorrido, Paradas de la ruta, como en el Figma. El botón de reservar (Reservar con saldo) no tiene acción todavía.

**Perfil del conductor:**
- **Datos.** Todos son de ejemplo. Solo el promedio y la cantidad de reseñas saldrán del backend; ver las brechas. No se muestran cédula, teléfono ni número de licencia.
- **Foto.** No hay: se ve la inicial, como en el Figma.
- **Estrellas.** Se rellenan enteras, redondeando el promedio (4.9 → 5). No hay media estrella.
- **Alto.** Los espacios y la tarjeta ceden para que todo se vea sin desplazar: ver `ProfileTemplate`. En 360 de ancho los datos del viaje ocupan 2 líneas y su tarjeta mide 160, no 140.
- **Sin perfil.** Una ruta sin datos o un bus que no es el 12. El Figma no lo define: aviso «Perfil no disponible», con textos propios.
- **Horizontal y 1:1.** El Figma no los define: ver `ProfileTemplate`.
- **Toques.** La tarjeta del viaje abre Paradas de la ruta y «Ver bus en el mapa», la pestaña Mapa.
- **Pendiente.** La bandera (reportar) no tiene acción; en el Figma tampoco navega.

**Paradas de la ruta:**
- **Título.** El Figma dice «12 paradas», pero su lista tiene 8: se cuentan las que hay. Ocupa 2 líneas si no cabe en una, como en el Figma.
- **Cantidad de paradas.** Son 8, como en este frame. En Mapa en vivo y Detalle de ruta el Figma dibuja 5 de la misma ruta: las otras 3 no están en el mapa.
- **Desde la UCE.** El Figma solo dibuja «Hacia la UCE». «Desde» usa las mismas paradas al revés, con horas de ejemplo calculadas desde las 17:30 con los intervalos de la mañana, hasta que el backend entregue horarios por sentido. No hay bus en curso: no se ven el bus, su insignia ni el tramo recorrido, y ninguna parada lleva detalle.
- **Hora de salida.** El Figma pone salida 06:30 y primera parada 06:22. Se muestran tal cual.
- **Alto.** Las separaciones, el mapa y las filas ceden para que todo se vea sin desplazar: ver `MapListTemplate`.
- **Mapa.** Es el real y no se mueve al tocarlo. Muestra el tramo por donde el bus se acerca a la parada del estudiante, no toda la ruta: en 150 de alto los marcadores se taparían. El tramo se centra a la derecha de la insignia «Bus 12 en vivo», para que el halo del bus quede siempre a 8 o más de ella (`routeStopsMap.ts`).
- **«Recordarme».** Termina a 30 del borde derecho, como en el Figma; en 360 de ancho llega al borde, para no tapar el detalle. En filas de menos de 62 sube hasta 8, para no tocar la hora de la parada siguiente.
- **Rutas sin datos.** El mismo aviso que Detalle de ruta.
- **Horizontal y 1:1.** El Figma no los define: ver `MapListTemplate`.
- **Toques.** El mapa abre Buses de la ruta.
- **Pendiente.** No tienen acción la estrella (Notificación ruta favorita), «Recordarme» ni tocar una parada (Programar recordatorio). Las dos pantallas de aviso y recordatorio están fuera de este plan.

**Buses de la ruta:**
- **Datos.** Todos son de ejemplo. El Bus 12, sus asientos y sus minutos salen del mismo viaje que Detalle de ruta: los minutos bajan con el bus.
- **Vuelta.** El Figma solo dibuja «Ida». «Vuelta» muestra solo el Bus 12, con datos de ejemplo: vacío y con salida a las 17:30, como en Paradas de la ruta.
- **Perfil del conductor.** Solo el Bus 12 lo tiene. El 4 y el 9 abren «Perfil no disponible»: en el prototipo todos llevan al perfil de Carlos Patiño.
- **Insignia.** En pantallas de menos de 390 de ancho va bajo la descripción, para que el título no pase de 2 líneas: ver `RowListTemplate`.
- **Alto.** Las separaciones y la leyenda ceden para que todo se vea sin desplazar: ver `RowListTemplate`.
- **Rutas sin buses.** El Figma no las define: aviso «Buses no disponibles», con textos propios.
- **Estrella.** Sin relleno y sin acción, como en este frame. En Paradas de la ruta el Figma la pinta rellena.
- **Horizontal y 1:1.** El Figma no los define: ver `RowListTemplate`.

**Plantillas:** las de `DashboardTemplate` y el panel inferior están en [Plantillas (Atomic Design)](#plantillas-atomic-design).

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
3. Crea en `src/app/navigation/` un componente que conecte la pantalla con sus fuentes de datos (como `StudentHomeTab`) y agrégalo a `TAB_SCREENS` en `RoleTabsNavigator.tsx`, con el nombre de su ruta. Las rutas que no están ahí usan `TemporaryTabScreen`. Las rutas de cada rol están en `ROLE_TAB_ROUTES` (`roleTabs.ts`); no cambies su orden, que es el de la `BottomNav`.
4. Si no es una pestaña (por ejemplo un detalle que se abre encima), agrégala como `Stack.Screen` en `RootNavigator.tsx`, junto a las pestañas del rol que la usa. Si lleva `<RoleBottomNav />`, indica en `STACK_ROUTE_TAB` (`roleTabs.ts`) qué pestaña marca; si no está ahí, marca la 1. Al tocar una pestaña, la pantalla se cierra y se vuelve a las pestañas ya montadas.

**Pantallas registradas** (`TAB_SCREENS` en `RoleTabsNavigator.tsx`):

| Rol | Ruta | Pantalla | Módulo |
|---|---|---|---|
| Estudiante | `StudentHome` | Inicio (`StudentHomeScreen`): saludo, bus en vivo, paradas cercanas y accesos. | `riders` |
| Estudiante | `StudentMap` | Mapa en vivo (`StudentLiveMapScreen`): llegada del bus, paradas de la ruta y zonas de riesgo con el botón de capas. | `tracking` |

Encima de las pestañas (`Stack.Screen` en `RootNavigator.tsx`), el estudiante tiene `StudentRoutes`: Rutas (`StudentRoutesScreen`, módulo `transit`), que se abre desde el buscador del mapa y marca la pestaña Mapa. Es una sola pantalla con dos vistas, «Para ti» (la inicial, con `DashboardTemplate`) y «Todas activas» (con `ListTemplate`); al cambiar de una a otra se conservan los datos y la búsqueda.

La burbuja de filtros de «Todas activas» y la del buscador del mapa abren `StudentRouteFilters`: Filtrar rutas (`RouteFiltersScreen`, módulo `transit`), sin `BottomNav`. Al aplicar, `popTo` lleva a Rutas con los filtros como parámetro (`filters`, datos simples que se pueden serializar; `routeFiltersNavigation.ts`):
- Desde «Todas activas» vuelve a la misma pantalla de Rutas, que conserva su vista y su búsqueda.
- Desde el mapa, Rutas no está abierta: ocupa el lugar de Filtrar rutas y, como llega con filtros, empieza en «Todas activas». Atrás vuelve al mapa.

Las tarjetas de Rutas, menos la primera de «Para ti», abren `StudentRouteDetail`: Detalle de ruta (`RouteDetailScreen`, módulo `tracking`), sin `BottomNav`. Recibe solo el id de la ruta (`routeId`). `transit` no conoce a `tracking`: avisa con `onRoutePress` y la navegación la hace `app/`.

El recorrido y el menú de Detalle de ruta, y la primera tarjeta de «Para ti» (`onRouteStopsPress`), abren `StudentRouteStops`: Paradas de la ruta (`RouteStopsScreen`, módulo `tracking`), sin `BottomNav`. También recibe solo `routeId`.

El mapa de Paradas de la ruta abre `StudentRouteBuses`: Buses de la ruta (`RouteBusesScreen`, módulo `tracking`), sin `BottomNav` y con el mismo `routeId`. Un bus abre el perfil de su conductor; si solo está programado, Detalle de ruta.

Los datos del encabezado de Detalle de ruta y los buses de Buses de la ruta abren `StudentDriverProfile`: Perfil del conductor (`DriverProfileScreen`, módulo `tracking`), sin `BottomNav` y con `routeId` y `busNumber`. Desde ahí, la tarjeta del viaje abre Paradas de la ruta y «Ver bus en el mapa» vuelve a las pestañas, en Mapa (`popTo`).

Resumen de los toques entre estas pantallas. Las demás tienen botón de volver; Mapa en vivo es una pestaña, y Rutas se cierra con la `BottomNav` o el atrás del sistema:

| Desde | Toque | Abre |
|---|---|---|
| Mapa en vivo | Buscador | Rutas, en «Para ti» |
| Mapa en vivo | Burbuja de filtros | Filtrar rutas |
| Rutas · Para ti | Primera tarjeta de «Tus más usadas» | Paradas de la ruta |
| Rutas · Para ti | Las demás tarjetas y la recomendada | Detalle de ruta |
| Rutas · Todas activas | Una tarjeta | Detalle de ruta |
| Rutas · Todas activas | Burbuja de filtros | Filtrar rutas |
| Filtrar rutas | Botón de aplicar | Rutas, en «Todas activas» |
| Detalle de ruta | Datos del encabezado | Perfil del conductor (Bus 12) |
| Detalle de ruta | Recorrido, o «Ver paradas de la ruta» en el menú | Paradas de la ruta |
| Paradas de la ruta | Mapa | Buses de la ruta |
| Buses de la ruta | Un bus en ruta, por salir o detenido | Perfil del conductor de ese bus |
| Buses de la ruta | Un bus programado | Detalle de ruta |
| Perfil del conductor | Tarjeta del viaje | Paradas de la ruta |
| Perfil del conductor | «Ver bus en el mapa» | Mapa en vivo |

Las demás pestañas (`StudentTrips`, `StudentProfile` y las del conductor y el admin) siguen con `TemporaryTabScreen`.

**Conexión de las pantallas.** `StudentHomeTab` y `StudentMapTab` crean las fuentes de datos, pasan `<RoleBottomNav />` y, en Inicio, la navegación a la pestaña Mapa. Van en `app/` porque un módulo no importa de `app/` ni su `presentation/` de `infrastructure/`. Las pantallas de Rutas y de una ruta se conectan igual, en su archivo `Student…Route.tsx`. Inicio, Mapa, Detalle, Paradas, Perfil y Buses usan la misma fuente (`studentLiveTripSource.ts`), así que muestran el mismo bus.

**Pantallas temporales.** `TemporaryTabScreen` (la misma en todas las pestañas sin pantalla propia) y el selector de rol de `useSessionRole` son solo para probar la navegación, la `BottomNav`, los avisos y el menú de ruta. `TemporaryMapModal` (USR-88) prueba el mapa desde el botón «Probar mapa». Están marcados TEMPORAL y se reemplazan con las pantallas reales de cada módulo y la sesión de identity.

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

## Módulos de `src/modules/`

Existen tres (USR-88). **Todos sus datos son de ejemplo:** cada módulo define en `application/` una interfaz (`…Source`) y en `infrastructure/` una clase `Sample…` que la cumple, sin red. `app/` elige cuál se usa. Para pasar a los datos reales se escribe un adaptador con la misma interfaz y se cambia en `src/app/navigation/`; las pantallas no cambian.

### `tracking`: viaje en vivo y zonas de riesgo

| Capa | Qué contiene |
|---|---|
| `domain/` | `liveTrip.ts` (modelo del viaje: ruta, paradas, bus y llegada), `routeGeometry.ts` (distancias, rumbo y avance sobre la ruta), `stopState.ts` (estado de cada parada según el bus), `riskZone.ts` y `riskZoneRoute.ts` (si la ruta cruza una zona alta), `tripStatus.ts` (estados del viaje y del bus, los mismos del backend), `routeDetail.ts` (el viaje, sus estados y los datos del encabezado de Detalle de ruta), `routeStops.ts` (paradas de los dos sentidos, cómo se deriva el contrario y qué tramo encuadra el mapa), `driverProfile.ts` (lo que un estudiante puede ver del conductor), `routeBuses.ts` (buses de los dos sentidos, qué estado se destaca y qué abre cada uno) |
| `application/` | `LiveTripSource` (`watch`, avisa con cada cambio), `RouteDetailSource`, `RouteStopsSource` y `RouteBusesSource` (`watch`, por ruta), `DriverProfileSource` (`watch`, por ruta y bus) y `RiskZoneSource` (`list`) |
| `infrastructure/` | `SampleLiveTripSource` (mueve el bus cada segundo), `sampleLiveTrip.ts` (sus datos), `SampleRouteDetailSource` y `SampleRouteStopsSource` (usan la `LiveTripSource` que reciben), `SampleDriverProfileSource` y `SampleRouteBusesSource` (usan la `RouteDetailSource` que reciben) y `SampleRiskZoneSource` |
| `presentation/` | `StudentLiveMapScreen` y sus partes (`PanelHeader`, `ArrivalPanel`, `StopsPanel`, `RiskAlert`, `RiskLegend`), `LiveTripHero`, `RouteDetailScreen`, `RouteStopsScreen`, `DriverProfileScreen`, `RouteBusesScreen`, los hooks `useLiveTrip`, `useNow`, `useRiskZones`, `useRouteDetail`, `useRouteStops`, `useDriverProfile` y `useRouteBuses`, y los textos |

**API pública:** `StudentLiveMapScreen`, `RouteDetailScreen`, `RouteStopsScreen`, `DriverProfileScreen`, `RouteBusesScreen`, `LiveTripHero`, los tipos `LiveTripSource`, `RouteDetailSource`, `RouteStopsSource`, `DriverProfileSource`, `RouteBusesSource` y `RiskZoneSource`, los del dominio, y las seis fuentes de ejemplo.

- `LiveTripHero` es el viaje en vivo resumido (`LiveBusHero` con el mapa). Lo usa Inicio, y solo esa tarjeta se vuelve a dibujar cada segundo.
- `RouteBusesScreen` está aquí, junto a Detalle, Paradas y Perfil, porque muestra el estado de los viajes en curso y comparte con ellas el Bus 12.
- `RouteDetailScreen` y `RouteStopsScreen` están aquí y no en `transit` porque casi todo lo que muestran es el viaje en vivo: trazado, bus, estado y hora de cada parada y minutos hasta la del estudiante.
- El estado del Bus 12 sale de `RouteDetail`: `tripStatus` («En curso» en Detalle) y `busStatus` («En ruta» en Perfil; si es nulo, se muestra el del viaje). El texto y el tono de cada insignia están en `tripStatusFormat.ts`. Un adaptador traduce `TripOut.status` y `bus_status` a esos valores sin tocar las pantallas.
- Una misma `SampleLiveTripSource` da el mismo recorrido a todas las pantallas que la escuchan.

### `riders`: Inicio del estudiante

| Capa | Qué contiene |
|---|---|
| `domain/` | `studentHome.ts` (nombre, notificaciones nuevas, salida de casa, parada de destino y accesos) y `greeting.ts` (saludo según la hora) |
| `application/` | `StudentHomeSource` (`getHome`) |
| `infrastructure/` | `SampleStudentHomeSource` |
| `presentation/` | `StudentHomeScreen`, `HomeHeader`, los hooks de `useStudentHome.ts` y los textos |

**API pública:** `StudentHomeScreen`, el tipo `StudentHomeSource`, los del dominio y `SampleStudentHomeSource`.

La pantalla usa `tracking` y `transit` solo por su `index.ts`.

### `transit`: paradas cercanas y rutas en servicio

| Capa | Qué contiene |
|---|---|
| `domain/` | `nearbyStop.ts`: `NearbyStop`, con lo que la app usa hoy de `NearbyStopOut` (id, nombre, distancia y minutos a pie). `routeSummary.ts`: `RouteSummary`, una ruta con su próximo viaje. `routeSearch.ts`: búsqueda por texto. `routeFilters.ts`: filtros y franja horaria. `forYouRoutes.ts`: rutas más usadas y recomendada |
| `application/` | `NearbyStopSource` (`listNearby`), `RouteListSource` (`listInService`) y `ForYouRoutesSource` (`getForYou`) |
| `infrastructure/` | `SampleNearbyStopSource`, `SampleRouteListSource`, `SampleForYouRoutesSource`, `SAMPLE_ROUTE_FILTERS` (valores iniciales de Filtrar rutas) y `SAMPLE_STUDENT_FACULTY` |
| `presentation/` | `StudentRoutesScreen` y sus partes (`ForYouView`, `AllRoutesView`, `RoutesHeader`, `RouteListCard`), `RouteFiltersScreen`, los hooks `useForYouRoutes` y `useRouteList` (los dos sobre `useLoadable`) y los textos |

**API pública:** `StudentRoutesScreen`, `RouteFiltersScreen`, los tipos `NearbyStopSource`, `RouteListSource`, `ForYouRoutesSource` y los del dominio, las tres fuentes de ejemplo, `SAMPLE_ROUTE_FILTERS` y `SAMPLE_STUDENT_FACULTY`.

Las pruebas de la lógica de los módulos están en `tests/src/modules/`, con la misma estructura que `src/`.

## Contextos del backend y módulos

Cada módulo se crea en la tarea que lo usa, no antes.

| Contexto | Qué resuelve | Módulo en la app |
|---|---|---|
| `identity` | Cuentas, sesión y roles | Previsto |
| `fleet` | Buses y conductores | Previsto |
| `transit` | Rutas, paradas y paradas cercanas | **Existe**: paradas cercanas y rutas en servicio |
| `riders` | Perfil del estudiante, favoritas, recordatorios y sección Para ti | **Existe**: pantalla de Inicio |
| `trips` | Viajes, reservas, abordaje y horarios semanales con suscripción y reserva automática | Previsto |
| `tracking` | Posición del bus en vivo y hora de llegada | **Existe**: viaje en vivo, paradas de la ruta y zonas de riesgo |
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

**Zonas de riesgo en `tracking`.** En el backend son de `monitoring`, y este documento las asignaba a ese futuro módulo. En la app quedaron en `tracking` (USR-88), porque hoy solo se usan como una capa de Mapa en vivo.

`devices` no tiene módulo porque la app no maneja los equipos IoT: ellos envían sus datos directamente al backend y el administrador los registra con la API. La app recibe las posiciones a través de `tracking`.

**Pagos/saldo y asistente** todavía no tienen contexto en el backend, así que tampoco tienen módulo aquí. Se decidirá cuando el backend los defina.

El detalle de los endpoints está en [`backend/README.md`](../../backend/README.md).

## Preguntas abiertas y brechas con el backend (USR-88)

**Lo que el backend no entrega hoy.** Hay que acordarlo antes de cambiar los datos de ejemplo por los reales:
1. **Zonas de riesgo para el estudiante.** `GET /risk-zones` responde 403 a un estudiante: solo lo permite a admin, soporte y conductor.
2. **Rutas.** No traen foto, línea ni código de línea, como «N1». Los viajes tampoco traen el número del bus (`VehicleOut` solo da la placa) ni si van «A tiempo».
3. **Para ti.** `GET /riders/me/usage` cuenta todos los viajes, no los de «este mes». `GET /riders/me/for-you` no trae la capacidad del bus (está en `GET /trips/upcoming`) ni el origen (está en `GET /routes`), y no recomienda por horario ni calcula el ahorro («8 Min menos»): sus motivos son favorita, frecuente o cercana. Tampoco hay minutos para el próximo bus de una ruta: el ETA es por viaje y parada. Faltan además la línea, su código y el número del bus, como en el punto 2.
4. **Inicio.** Ningún endpoint entrega la hora de salir de casa, los minutos caminando hasta la parada del estudiante, su destino ni si hay notificaciones nuevas. `GET /riders/me/for-you` da próximas salidas sugeridas, que esta pantalla no muestra. `GET /stops/nearby` sí da los minutos caminando a cada parada cercana.
5. **Filtrar rutas.** No hay endpoint de filtros. El horario y los asientos se filtran en la app con `GET /trips/upcoming` (`scheduled_departure`, `available_seats`), y el sentido se deduce del origen y destino de `GET /routes`. Falta:
   - Si el vehículo es accesible (rampa y asientos preferentes).
   - La relación entre paradas y facultades. `GET /riders/me` sí trae `faculty`, pero es texto libre y puede venir vacío.
   - El origen aproximado del estudiante, como nombre de lugar.
6. **Detalle de ruta.** `GET /routes/{id}` da nombre, origen, destino, `polyline` y paradas; `GET /trips/upcoming`, los asientos, la salida y el estado; `GET /tracking/trips/{id}/eta`, los minutos hasta una parada; y `POST /trips/{id}/reservations` hace la reserva. Falta:
   - El número del bus (`VehicleOut` solo trae la placa y el modelo).
   - La hora estimada y el estado (hecha o actual) de cada parada.
   - Los minutos que dura el viaje.
   - Qué asiento se ofrece para reservar.
   - Cuál es la parada del estudiante.
7. **Paradas de la ruta.** `GET /routes/{id}` da las paradas (nombre y orden) y la `polyline`. Falta la hora y el estado de cada parada, los horarios de cada sentido, cuántos estudiantes esperan y cuál es la parada del estudiante.
8. **Perfil del conductor.** `GET /ratings/drivers/{driver_id}` da el promedio (`average`) y la cantidad de reseñas (`count`); el `driver_id` viene en el viaje (`TripOut`). Un estudiante no puede obtener el nombre, la foto, si está verificado, el tipo de licencia, los años en la UCE, los viajes, la puntualidad, los incidentes ni los comentarios (`recent` solo llega al conductor y a los administradores). `DriverOut` trae datos sensibles (cédula, teléfono, licencia): no se debe usar aquí.
9. **Buses de la ruta.** `GET /trips/upcoming?route_id=` da los viajes programados o en curso de una ruta (`status`, `bus_status`, `scheduled_departure`, `capacity`, `occupied_seats`, `available_seats`). `GET /trips` da lo mismo con más filtros, pero solo al personal. Falta el número del bus (solo `vehicle_id`), el nombre del conductor (solo `driver_id`), los minutos hasta la parada del estudiante para toda la lista (`GET /tracking/trips/{id}/eta?stop_id=` es de un viaje a la vez) y si el viaje es de ida o de vuelta.

**Pendiente de decidir o completar:**
1. **Fotos.** El Figma usa fotos en las paradas y una imagen en la tarjeta del bus. Aquí hay un recuadro neutro y el mapa real.
2. **Logo de Google.** En vertical lo tapa el panel inferior de Mapa en vivo, y en Inicio, el panel de la tarjeta del bus. Las condiciones de uso de Google piden que se vea.
3. **Botón de capas.** El Figma no define su acción; hoy enciende y apaga las zonas de riesgo.
4. **Carga y error.** El Figma no los define. Mientras carga, se ve solo el fondo o el espacio vacío. Rutas muestra un aviso con reintento si falla; las pantallas de una ruta, un aviso si no hay datos. Las fuentes con `watch` todavía no avisan de un error.
5. **Márgenes superiores fijos.** El mínimo de 54 de `Screen` (Detalle, Recarga, Chat, Solo un aviso y Lista en 1:1, y Dashboard en 1:1 y en horizontal sin `splitLandscape`) y el de 59 de los controles del mapa se revisan en la tarea final, USR-98.

**Datos inventados.** Las zonas de riesgo no son datos reales de seguridad. La ruta une las paradas en línea recta, algunas paradas no están en su lugar real, y las horas y los tiempos son de ejemplo.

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
