import { getMapListBottom, LIST_BOTTOM_AIR } from '@shared/ui/templates/mapListLayout';
import {
  getBadgePlacement,
  getRowListColumns,
  getRowListHeight,
  getRowListLayout,
  ROW_LIST_FIGMA,
  ROW_LIST_MIN,
  type MeasuredRows,
} from '@shared/ui/templates/rowListLayout';
import { getSafeTop } from '@shared/ui/templates/screenLayout';

// Altos de las 4 filas de Buses de la ruta, según las líneas que ocupa cada texto con el ancho real de la fuente Inter.
const sum = (heights: number[]) => ({ height: heights.reduce((total, height) => total + height, 0), count: heights.length });
const ROWS_345 = sum([120, 104, 104, 84]); // insignia a la derecha
const ROWS_312 = sum([114, 114, 98, 84]); // insignia debajo
const LEGEND = 56;

const getAvailable = (height: number, insetTop: number, insetBottom: number) =>
  height - getSafeTop(insetTop) - getMapListBottom(insetBottom) - LIST_BOTTOM_AIR;
const layoutOf = (availableHeight: number, rows: MeasuredRows) =>
  getRowListLayout({ availableHeight, legendHeight: LEGEND, rows });
const FIGMA = { ...ROW_LIST_FIGMA, fits: true, isReady: true };

describe('getBadgePlacement', () => {
  it('a la derecha con el ancho del Figma, también si el teléfono redondea 393 a 392,7', () => {
    for (const screen of [393, 392.7, 390, 412]) expect(getBadgePlacement(screen - 48)).toBe('end');
  });

  it('debajo en pantallas más angostas, sin importar el alto', () => {
    for (const screen of [384, 375, 360, 320]) expect(getBadgePlacement(screen - 48)).toBe('below');
  });
});

describe('getRowListHeight', () => {
  it('con las medidas del Figma termina en y = 706, contando los 54 de arriba', () => {
    expect(54 + getRowListHeight(ROW_LIST_FIGMA, ROWS_345, LEGEND)).toBe(706);
  });
});

describe('getRowListLayout', () => {
  it('393 × 852: las medidas exactas del Figma, con cualquier área segura', () => {
    for (const [top, bottom] of [[46, 0], [24, 24], [34, 48], [59, 34]]) {
      expect(layoutOf(getAvailable(852, top, bottom), ROWS_345)).toEqual(FIGMA);
    }
  });

  it('360 × 800: las separaciones del Figma, con 3 botones y con gestos', () => {
    expect(getRowListHeight(ROW_LIST_FIGMA, ROWS_312, LEGEND)).toBe(650);
    expect(getAvailable(800, 34, 48)).toBe(698);
    expect(layoutOf(getAvailable(800, 34, 48), ROWS_312)).toEqual(FIGMA);
    expect(layoutOf(getAvailable(800, 24, 24), ROWS_312)).toEqual(FIGMA);
  });

  it('360 × 740 con 3 botones: ceden las separaciones, y cabe', () => {
    const available = getAvailable(740, 34, 48);
    const layout = layoutOf(available, ROWS_312);
    expect(available).toBe(638);
    expect(layout).toMatchObject({ gap: 10, legendPadding: 12, fits: true });
    expect(layout.rowGap).toBeCloseTo(9.67);
    expect(getRowListHeight(layout, ROWS_312, LEGEND)).toBeCloseTo(available - 1);
  });

  it('cede en orden: separaciones entre bloques, entre filas y leyenda', () => {
    // Se resta 1 más por el redondeo a píxeles.
    expect(layoutOf(650 - 5, ROWS_312)).toMatchObject({ gap: 12, rowGap: 10, legendPadding: 12 });
    expect(layoutOf(650 - 14, ROWS_312)).toMatchObject({ gap: 10, rowGap: 9, legendPadding: 12 });
    expect(layoutOf(650 - 19, ROWS_312)).toMatchObject({ gap: 10, rowGap: 8, legendPadding: 11, fits: true });
  });

  it('600 × 600: ni con los mínimos cabe, y se desplaza la lista', () => {
    expect(layoutOf(getAvailable(600, 34, 48), ROWS_345)).toEqual({ ...ROW_LIST_MIN, fits: false, isReady: true });
  });

  it('sin todas las medidas, las del Figma', () => {
    expect(getRowListLayout({ availableHeight: 698, legendHeight: LEGEND })).toEqual({ ...FIGMA, isReady: false });
  });
});

describe('getRowListColumns', () => {
  // Título de 190, dos botones de 44 con 12 de separación y 16 de holgura.
  const BAR = 318;
  // Dos segmentos iguales, con 4 de relleno y de separación: el texto más largo mide 144,8.
  const getSegmentWidth = (selectorWidth: number) => (selectorWidth - 3 * 4) / 2;

  it('802 × 360 con los botones a un lado: barra y selector en una fila, y columnas del ancho del Figma', () => {
    expect(getRowListColumns(802 - 48 - 48, 10, BAR)).toEqual({ columnWidth: 345, isHeaderInline: true });
  });

  it('802 × 360 con botones a un lado y cámara (34) al otro: el selector baja a otra fila', () => {
    expect(getRowListColumns(802 - 48 - 34 - 48, 10, BAR)).toEqual({ columnWidth: 331, isHeaderInline: false });
  });

  it('640 × 360: el selector baja a otra fila', () => {
    expect(getRowListColumns(640 - 48 - 48, 10, BAR)).toEqual({ columnWidth: 267, isHeaderInline: false });
  });

  it('no se estiran en una pantalla más ancha', () => {
    expect(getRowListColumns(1200, 10, BAR)).toEqual({ columnWidth: 345, isHeaderInline: true });
  });

  it('el texto más largo cabe en su segmento con el selector del Figma y en 360 de ancho', () => {
    expect(getSegmentWidth(345)).toBe(166.5);
    expect(getSegmentWidth(312)).toBeGreaterThan(144.8);
  });
});
