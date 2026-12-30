import {
  getRouteFilterSpacing,
  getRouteFilterWidths,
  ROUTE_FILTER_SAVINGS,
} from '@modules/transit/presentation/routeFilterLayout';
import { getFormDensity, getFormSavings, getFormSpacing } from '@shared/ui/templates/formSpacing';
import { getSafeTop, getScreenInsets } from '@shared/ui/templates/screenLayout';

const TOP_BAR = 64;
const BUTTON = 56;
const FIELD = 18 + 8 + 56;
// Filas sin relleno: borde de 2 y textos de 20 (título), 2 y 16 (descripción), o la burbuja de 44.
const ROW = 46;
const ROW_TWO_LINE_TITLE = 60;
const ROW_TWO_LINE_DESCRIPTION = 56;
const SAVINGS = ROUTE_FILTER_SAVINGS + getFormSavings(2);

function getContentHeight(rows: number[], density: number) {
  const outer = getFormSpacing(density);
  const inner = getRouteFilterSpacing(density);
  const card = 2 * inner.cardPadding + 2 * FIELD + inner.fieldsGap;
  const options = 12 + 48 + 44 + 5 * inner.optionsGap + rows.reduce((sum, row) => sum + row + 2 * inner.rowPadding, 0);
  return outer.top + card + outer.block + options + outer.bottom;
}

const getAvailable = (height: number, insetTop: number, insetBottom: number) =>
  height - getSafeTop(insetTop) - TOP_BAR - BUTTON - getScreenInsets(insetTop, insetBottom).bottom;

describe('alto de Filtrar rutas', () => {
  const FIGMA_ROWS = [ROW_TWO_LINE_TITLE, ROW, ROW];
  // En 360 de ancho, la descripción de "Accesible" ocupa 2 líneas.
  const NARROW_ROWS = [ROW_TWO_LINE_TITLE, ROW_TWO_LINE_DESCRIPTION, ROW];

  it('con densidad 1 mide lo del Figma: 764 de y = 54 a y = 818', () => {
    expect(TOP_BAR + getContentHeight(FIGMA_ROWS, 1) + BUTTON).toBe(764);
  });

  it('el ahorro declarado es la diferencia real entre las dos densidades', () => {
    expect(SAVINGS).toBe(78);
    expect(getContentHeight(FIGMA_ROWS, 1) - getContentHeight(FIGMA_ROWS, 0)).toBe(SAVINGS);
  });

  it('360 × 800 con 3 botones: faltan 64, se compacta y cabe', () => {
    const available = getAvailable(800, 34, 48);
    const figmaHeight = getContentHeight(NARROW_ROWS, 1);
    expect(available).toBe(590);
    expect(figmaHeight - available).toBe(64);
    expect(available - getContentHeight(NARROW_ROWS, 0)).toBe(14);
    const density = getFormDensity(figmaHeight, available, SAVINGS);
    expect(density).toBeGreaterThan(0);
    expect(getContentHeight(NARROW_ROWS, density)).toBeCloseTo(available - 1);
  });

  it('393 × 852 con áreas seguras de 59 y 34: faltan 13 y cabe', () => {
    const available = getAvailable(852, 59, 34);
    const figmaHeight = getContentHeight(FIGMA_ROWS, 1);
    expect(figmaHeight - available).toBe(13);
    expect(getContentHeight(FIGMA_ROWS, getFormDensity(figmaHeight, available, SAVINGS))).toBeCloseTo(available - 1);
  });
});

describe('getRouteFilterWidths', () => {
  it('desde 365 usa los del Figma; en pantallas más angostas, menores', () => {
    expect(getRouteFilterWidths(365)).toEqual({ chipsGap: 8, rowPaddingHorizontal: 14 });
    expect(getRouteFilterWidths(360)).toEqual({ chipsGap: 4, rowPaddingHorizontal: 12 });
  });
});
