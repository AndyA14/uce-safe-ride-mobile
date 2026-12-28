// Cálculos de la plantilla Mapa + panel: dónde va el panel según la forma de la pantalla.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.
import type { ScreenShape } from '@shared/theme/layout';

import { SHEET_DEFAULT_INDEX, SHEET_SNAP_POINTS, clampSnapPoints, withMidHeight } from './bottomSheetMath';

// Medidas del Figma (Estudiante/Mapa en vivo, Admin/Flota en vivo, Conductor/Navegación).
// Controles flotantes a 59 del borde superior. El esquema de Plantillas usa 54,
// pero el prototipo usa 59 y es el que se sigue.
export const MAP_CONTROLS_TOP = 59;
export const MAP_CONTROLS_HEIGHT = 56;
export const MAP_CONTROLS_GAP = 16;
// Espacio de arriba que el panel no debe tapar: los controles y su separación.
export const MAP_CONTROLS_RESERVE = MAP_CONTROLS_TOP + MAP_CONTROLS_HEIGHT + MAP_CONTROLS_GAP;

// Ancho del panel del Figma.
export const SIDE_PANEL_WIDTH = 393;

// sheet: panel arrastrable abajo. half: panel fijo en la mitad inferior. side: panel a la derecha.
export type MapPanelMode = 'sheet' | 'half' | 'side';

export type MapPanelLayout = {
  mode: MapPanelMode;
  snapPoints: readonly number[];
  maxHeight: number;
  panelWidth: number;
};

export function getMapPanelLayout(width: number, height: number, shape: ScreenShape): MapPanelLayout {
  if (shape === 'portrait') {
    // Como el Figma: 3 alturas, sin tapar los controles.
    return { mode: 'sheet', snapPoints: SHEET_SNAP_POINTS, maxHeight: height - MAP_CONTROLS_RESERVE, panelWidth: width };
  }
  if (shape === 'square') {
    // No está en el Figma: en 1:1 el panel queda fijo en la mitad inferior, sin arrastre real.
    return { mode: 'half', snapPoints: [Math.round(height / 2)], maxHeight: height, panelWidth: width };
  }
  // No está en el Figma: en 16:9 el panel va a la derecha a todo el alto,
  // con el ancho del Figma y sin pasar de la mitad de la pantalla.
  return {
    mode: 'side',
    snapPoints: [height],
    maxHeight: height,
    panelWidth: Math.min(SIDE_PANEL_WIDTH, Math.round(width / 2)),
  };
}

export type MapPanelPadding = { top: number; bottom: number };

// Lo que tapan del mapa el primer control (56 de alto) y el panel en su altura inicial por defecto.
// No cuenta lo que haya debajo del primer control ni sigue al panel cuando se arrastra.
// midHeight: la misma que se le pase a MapPanelTemplate.
export function getMapPanelPadding(
  width: number,
  height: number,
  shape: ScreenShape,
  insetTop: number,
  midHeight?: number,
): MapPanelPadding {
  const { mode, snapPoints, maxHeight } = getMapPanelLayout(width, height, shape);
  const points = withMidHeight(clampSnapPoints(snapPoints, maxHeight), midHeight);
  const panelHeight = points[Math.min(SHEET_DEFAULT_INDEX, points.length - 1)];
  return {
    top: Math.max(insetTop, MAP_CONTROLS_TOP) + MAP_CONTROLS_HEIGHT + MAP_CONTROLS_GAP,
    // Con el panel a la derecha, el mapa termina donde empieza el panel: abajo no lo tapa nada.
    bottom: mode === 'side' ? 0 : panelHeight,
  };
}
