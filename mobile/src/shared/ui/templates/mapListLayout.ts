// Cálculos de MapListTemplate: cuánto ceden las separaciones, el mapa y las filas para que la lista se vea completa.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.

export type MapListLayout = {
  /** Entre bloques: barra, mapa, selector y lista. */
  gap: number;
  mapHeight: number;
  /** De una fila a la siguiente. La última no cuenta: solo mide su texto. */
  rowHeight: number;
};

// Medidas del Figma (Estudiante/Paradas de la ruta).
export const MAP_LIST_FIGMA: MapListLayout = { gap: 14, mapHeight: 150, rowHeight: 64 };
// Mínimos propios, para pantallas bajas.
export const MAP_LIST_MIN: MapListLayout = { gap: 10, mapHeight: 110, rowHeight: 54 };
const GAP_COUNT = 3;
const TOP_BAR_HEIGHT = 64;
const SELECTOR_HEIGHT = 48;
const LAST_ROW_HEIGHT = 20; // una línea de labelLarge
/** Aire bajo la lista, sobre el área segura. Con BOTTOM_INSET_MIN suma los 24 del Figma. */
export const LIST_BOTTOM_AIR = 12;
const BOTTOM_INSET_MIN = 12;
// Margen por el redondeo a píxeles: sin él, un contenido ajustado al límite podría desplazarse.
const ROUNDING_MARGIN = 1;

/** Espacio bajo la lista que no es suyo: el área segura (botones del sistema) o, si es menor, 12. */
export function getMapListBottom(insetBottom: number): number {
  return Math.max(insetBottom, BOTTOM_INSET_MIN);
}

/** Alto que ocupa todo, con el aire de abajo. `fontScale`: tamaño de letra del sistema. */
export function getMapListHeight({ gap, mapHeight, rowHeight }: MapListLayout, rowCount: number, fontScale = 1): number {
  const listHeight = rowHeight * Math.max(rowCount - 1, 0) + LAST_ROW_HEIGHT * fontScale;
  return TOP_BAR_HEIGHT + mapHeight + SELECTOR_HEIGHT + GAP_COUNT * gap + listHeight + LIST_BOTTOM_AIR;
}

/**
 * `availableHeight`: el de la pantalla sin las áreas seguras. Si alcanza, las medidas del Figma. Si no, ceden en orden:
 * separaciones, mapa y filas. Si ni con los mínimos cabe, se queda en ellos y la lista se desplaza.
 */
export function getMapListLayout(availableHeight: number, rowCount: number, fontScale = 1): MapListLayout {
  const figmaHeight = getMapListHeight(MAP_LIST_FIGMA, rowCount, fontScale);
  let missing = figmaHeight > availableHeight ? figmaHeight - availableHeight + ROUNDING_MARGIN : 0;

  // Baja una medida que se repite `count` veces, sin pasar de su mínimo, y descuenta lo ahorrado.
  const shrink = (key: keyof MapListLayout, count: number) => {
    const saved = Math.min(missing, (MAP_LIST_FIGMA[key] - MAP_LIST_MIN[key]) * count);
    missing -= saved;
    return count > 0 ? MAP_LIST_FIGMA[key] - saved / count : MAP_LIST_FIGMA[key];
  };

  const gap = shrink('gap', GAP_COUNT);
  const mapHeight = shrink('mapHeight', 1);
  const rowHeight = shrink('rowHeight', Math.max(rowCount - 1, 0));
  return { gap, mapHeight, rowHeight };
}
