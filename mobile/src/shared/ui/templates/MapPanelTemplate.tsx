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
  /**
   * Aviso encima de sheetPeek. Se abre y se cierra con isBannerVisible (por defecto false) y no se ve en la
   * altura mínima. Se pasa siempre, también cerrado, para que el cierre se pueda animar.
   */
  sheetBanner?: ReactNode;
  isBannerVisible?: boolean;
  /** Altura media del panel, si no es la de siempre (352). No aplica en horizontal ni en 1:1. */
  midHeight?: number;
  /** Bloque 4: barra inferior, encima del panel. La navegación del conductor no la tiene. */
  bottomNav?: ReactNode;
  /** Altura inicial del panel, como índice de sus alturas. Por defecto la media. */
  initialSnapIndex?: number;
  /**
   * No está en el Figma: altura pedida desde afuera, como índice de sus alturas. El panel va a ella cuando cambia;
   * después se puede arrastrar igual. undefined: no pide ninguna y el panel se queda donde está.
   */
  snapIndex?: number;
  /** No está en el Figma: ver onCollapse de BottomSheet. Debe ser estable (useCallback). */
  onCollapse?: () => void;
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
  sheetBanner,
  isBannerVisible,
  midHeight,
  bottomNav,
  initialSnapIndex,
  snapIndex,
  onCollapse,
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
  // y sin ella es 34. Con nav: su alto (68) y su distancia al borde, donde no llega el contenido,
  // más 16 de separación.
  const sheetBottomInset = bottomNav ? BOTTOM_NAV_HEIGHT + navBottom : navBottom;
  const sheetContentGap = bottomNav ? NAV_GAP : 0;
  // No está en el Figma: en horizontal y 1:1, los botones del sistema o el recorte de la cámara pueden quedar
  // a los lados. En vertical no se aplica, para no cambiar las medidas del Figma.
  // En horizontal el panel solo toca el borde derecho de la pantalla, y los controles, el izquierdo.
  const leftInset = layout.mode === 'sheet' ? 0 : insets.left;
  const rightInset = layout.mode === 'sheet' ? 0 : insets.right;
  const sheetLeftInset = layout.mode === 'side' ? 0 : leftInset;

  const rootStyle: ViewStyle = { flex: 1, backgroundColor: colors.bg.app };

  // La BottomNav flota encima del panel.
  const navStyle: ViewStyle = {
    position: 'absolute',
    bottom: navBottom,
    left: SIDE_MARGIN + sheetLeftInset,
    right: SIDE_MARGIN + rightInset,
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
      contentBottomGap={sheetContentGap}
      leftInset={sheetLeftInset}
      rightInset={rightInset}
      peek={sheetPeek}
      banner={sheetBanner}
      isBannerVisible={isBannerVisible}
      midHeight={midHeight}
      snapIndex={snapIndex}
      onCollapse={onCollapse}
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
            paddingLeft: SIDE_MARGIN + leftInset,
            paddingRight: SIDE_MARGIN,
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
        style={{
          position: 'absolute',
          top: controlsTop,
          left: 0,
          right: 0,
          paddingLeft: SIDE_MARGIN + leftInset,
          paddingRight: SIDE_MARGIN + rightInset,
        }}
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
