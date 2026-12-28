// Plantilla "Mapa + panel" del Figma (página Plantillas; pantallas Estudiante/Mapa en vivo,
// Admin/Flota en vivo y Conductor/Navegación).
// Bloques: mapa a pantalla completa, controles flotantes, panel inferior (BottomSheet)
// y BottomNav flotando encima del panel (opcional: la navegación del conductor no la tiene).
// Solo distribuye: cada bloque llega armado por props.
import { useMemo, type ReactNode } from 'react';
import { StyleSheet, View, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useLayout, useTheme } from '@shared/theme';

import { BottomSheet } from './BottomSheet';
import { MAP_CONTROLS_TOP, getMapPanelLayout } from './mapPanelLayout';
import { CONTENT_MAX_WIDTH, SCREEN_BOTTOM_MIN } from './screenLayout';

export type MapPanelTemplateProps = {
  /** Bloque 1: mapa, de fondo. Debe llenar su contenedor (flex: 1 o StyleSheet.absoluteFill). */
  map: ReactNode;
  /** Bloque 2: controles flotantes sobre el mapa. */
  controls: ReactNode;
  /** Bloque 3: contenido del panel inferior. */
  sheet: ReactNode;
  /**
   * No está en el Figma: inicio del panel, encima de sheet y lo único que se ve en la altura mínima.
   * sheet aparece con fundido al subir. Sin él, sheet se ve siempre.
   */
  sheetPeek?: ReactNode;
  /** Bloque 4: barra inferior, encima del panel. La navegación del conductor no la tiene. */
  bottomNav?: ReactNode;
  /** Altura inicial del panel, como índice de sus alturas. Por defecto la media. */
  initialSnapIndex?: number;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const SIDE_MARGIN = spacing.xl; // 24: controles y BottomNav de 345 en 393
const BOTTOM_NAV_HEIGHT = 68; // alto de la BottomNav
const NAV_GAP = spacing.lg; // 16: entre el contenido del panel y la BottomNav

export function MapPanelTemplate({
  map,
  controls,
  sheet,
  sheetPeek,
  bottomNav,
  initialSnapIndex,
}: MapPanelTemplateProps) {
  const { colors } = useTheme();
  const { width, height, shape } = useLayout();
  const insets = useSafeAreaInsets();
  const layout = useMemo(() => getMapPanelLayout(width, height, shape), [width, height, shape]);

  // No está en el Figma: los controles quedan a 59 del borde (lo que usa el prototipo; el esquema
  // de Plantillas dice 54), o más abajo si el área segura del teléfono es mayor.
  const controlsTop = Math.max(insets.top, MAP_CONTROLS_TOP);
  const navBottom = Math.max(insets.bottom, SCREEN_BOTTOM_MIN);
  // No está en el Figma un valor único: con BottomNav el relleno inferior del panel va de 108 a 123,
  // y sin ella es 34. Con nav: su alto (68), su distancia al borde y 16 de separación.
  const sheetBottomInset = bottomNav ? BOTTOM_NAV_HEIGHT + navBottom + NAV_GAP : navBottom;

  const rootStyle: ViewStyle = { flex: 1, backgroundColor: colors.bg.app };

  // La BottomNav flota encima del panel.
  const navStyle: ViewStyle = {
    position: 'absolute',
    bottom: navBottom,
    left: SIDE_MARGIN,
    right: SIDE_MARGIN,
    zIndex: 1,
  };

  const sheetElement = (
    <BottomSheet
      // Al cambiar de modo (por ejemplo, al girar) el panel vuelve a su altura inicial.
      key={layout.mode}
      snapPoints={layout.snapPoints}
      maxHeight={layout.maxHeight}
      initialIndex={initialSnapIndex}
      bottomInset={sheetBottomInset}
      peek={sheetPeek}
    >
      {sheet}
    </BottomSheet>
  );

  if (layout.mode === 'side') {
    // No está en el Figma: en horizontal el mapa va a la izquierda y el panel a la derecha,
    // a todo el alto y fijo (sin arrastre real: tiene una sola altura).
    const panelWidth = layout.panelWidth;

    return (
      <View style={rootStyle}>
        {/* El mapa llega hasta el borde izquierdo del panel (right = panelWidth) en vez de usar
            un ancho calculado con useWindowDimensions: en Android ese ancho puede ser menor que el
            de la vista raíz (barras del sistema o recortes de pantalla en horizontal) y quedaba una
            franja del fondo entre el mapa y el panel. */}
        <View style={{ position: 'absolute', left: 0, top: 0, bottom: 0, right: panelWidth, overflow: 'hidden' }}>
          <View style={StyleSheet.absoluteFill}>{map}</View>
        </View>
        <View
          pointerEvents="box-none"
          style={{
            position: 'absolute',
            top: controlsTop,
            left: 0,
            right: panelWidth,
            paddingHorizontal: SIDE_MARGIN,
          }}
        >
          {controls}
        </View>
        <View style={{ position: 'absolute', top: 0, bottom: 0, right: 0, width: panelWidth }}>
          {sheetElement}
          {bottomNav ? <View style={navStyle}>{bottomNav}</View> : null}
        </View>
      </View>
    );
  }

  // No está en el Figma: en cuadrada el panel queda fijo en la mitad inferior (sin arrastre real),
  // y los controles y la BottomNav se centran sin pasar de CONTENT_MAX_WIDTH (480).
  const isSquare = layout.mode === 'half';
  const limitStyle: ViewStyle | undefined = isSquare
    ? { width: '100%', maxWidth: CONTENT_MAX_WIDTH, alignSelf: 'center' }
    : undefined;

  return (
    <View style={rootStyle}>
      <View style={StyleSheet.absoluteFill}>{map}</View>
      <View
        pointerEvents="box-none"
        style={{ position: 'absolute', top: controlsTop, left: 0, right: 0, paddingHorizontal: SIDE_MARGIN }}
      >
        <View pointerEvents="box-none" style={limitStyle}>
          {controls}
        </View>
      </View>
      {sheetElement}
      {bottomNav ? (
        <View pointerEvents="box-none" style={navStyle}>
          <View style={limitStyle}>{bottomNav}</View>
        </View>
      ) : null}
    </View>
  );
}
