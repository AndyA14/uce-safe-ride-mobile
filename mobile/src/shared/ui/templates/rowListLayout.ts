// Cálculos de RowListTemplate: dónde va la insignia de cada fila, cuánto ceden las separaciones y la leyenda para que
// todo se vea sin desplazar, y cómo se reparte el ancho en horizontal.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.

/** Dónde va la insignia de cada fila: a la derecha, como en el Figma, o debajo del texto. */
export type BadgePlacement = 'end' | 'below';

export type RowListSpacing = {
  /** Entre bloques: barra, selector, lista y leyenda. */
  gap: number;
  /** Entre filas. */
  rowGap: number;
  /** Relleno de la leyenda, arriba y abajo. */
  legendPadding: number;
};

export type RowListLayout = RowListSpacing & {
  /** Si todo se ve sin desplazar. Si no, se desplaza solo la lista. */
  fits: boolean;
  /** Si ya están todas las medidas que hacen falta. */
  isReady: boolean;
};

/** Las filas medidas: `height` es la suma de sus altos, sin separaciones. */
export type MeasuredRows = { height: number; count: number };

export type RowListMeasures = {
  /** Alto de la pantalla sin las áreas seguras ni el aire de abajo. */
  availableHeight?: number;
  /** Alto de la leyenda con el relleno del Figma. */
  legendHeight?: number;
  rows?: MeasuredRows;
};

// Medidas del Figma (Estudiante/Buses de la ruta).
export const ROW_LIST_FIGMA: RowListSpacing = { gap: 14, rowGap: 10, legendPadding: 12 };
// Mínimos propios, para pantallas bajas.
export const ROW_LIST_MIN: RowListSpacing = { gap: 10, rowGap: 8, legendPadding: 10 };
/** Ancho de una fila en el Figma. En 1:1 y horizontal no se estiran más. */
export const ROW_WIDTH = 345;
// Con menos ancho, la insignia va debajo. 342 es una pantalla de 390, el ancho del TopBar en el Figma: así también entran
// las de 393, que algunos teléfonos redondean a 392,7.
const BADGE_AT_END_MIN_WIDTH = 342;
const GAP_COUNT = 3;
const TOP_BAR_HEIGHT = 64;
const SELECTOR_HEIGHT = 48;
// Margen por el redondeo a píxeles: sin él, un contenido ajustado al límite podría no caber.
const ROUNDING_MARGIN = 1;

/** Alto que ocupa todo, sin las áreas seguras ni el aire de abajo. `legendHeight`, con el relleno del Figma. */
export function getRowListHeight(spacing: RowListSpacing, { height, count }: MeasuredRows, legendHeight: number): number {
  const legend = legendHeight - 2 * (ROW_LIST_FIGMA.legendPadding - spacing.legendPadding);
  return (
    TOP_BAR_HEIGHT + SELECTOR_HEIGHT + GAP_COUNT * spacing.gap + height + Math.max(count - 1, 0) * spacing.rowGap + legend
  );
}

/**
 * Depende solo del ancho de la fila, no del alto que sobre: en una más angosta que la del Figma, la insignia a la derecha
 * deja al texto unos 90 y el título se parte en 3 líneas.
 */
export function getBadgePlacement(rowWidth: number): BadgePlacement {
  return rowWidth < BADGE_AT_END_MIN_WIDTH ? 'below' : 'end';
}

/**
 * Si alcanza el alto, las medidas del Figma. Si no, ceden en orden: separaciones entre bloques, entre filas y leyenda.
 * Si ni con los mínimos cabe, se queda en ellos y la lista se desplaza.
 */
export function getRowListLayout({ availableHeight, legendHeight, rows }: RowListMeasures): RowListLayout {
  if (availableHeight === undefined || legendHeight === undefined || rows === undefined) {
    return { ...ROW_LIST_FIGMA, fits: true, isReady: false };
  }
  const figmaHeight = getRowListHeight(ROW_LIST_FIGMA, rows, legendHeight);
  let missing = figmaHeight > availableHeight ? figmaHeight - availableHeight + ROUNDING_MARGIN : 0;

  // Baja una medida que se repite `count` veces, sin pasar de su mínimo, y descuenta lo ahorrado.
  const shrink = (key: keyof RowListSpacing, count: number) => {
    const saved = Math.min(missing, (ROW_LIST_FIGMA[key] - ROW_LIST_MIN[key]) * count);
    missing -= saved;
    return count > 0 ? ROW_LIST_FIGMA[key] - saved / count : ROW_LIST_FIGMA[key];
  };

  const gap = shrink('gap', GAP_COUNT);
  const rowGap = shrink('rowGap', Math.max(rows.count - 1, 0));
  const legendPadding = shrink('legendPadding', 2);
  return { gap, rowGap, legendPadding, fits: missing === 0, isReady: true };
}

export type RowListColumns = {
  /** Ancho de cada una de las dos columnas de filas. */
  columnWidth: number;
  /** Si la barra y el selector caben en una misma fila. Si no, el selector va debajo de la barra. */
  isHeaderInline: boolean;
};

/**
 * Horizontal. `barMinWidth`: lo que necesita la barra, sin sus márgenes, para su título en una línea. El selector mide
 * siempre como en el Figma, o todo el ancho si no alcanza.
 */
export function getRowListColumns(usableWidth: number, columnGap: number, barMinWidth: number): RowListColumns {
  const columnWidth = Math.min((usableWidth - columnGap) / 2, ROW_WIDTH);
  const contentWidth = 2 * columnWidth + columnGap;
  return { columnWidth, isHeaderInline: contentWidth >= barMinWidth + columnGap + ROW_WIDTH };
}
