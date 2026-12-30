import {
  getMapListBottom,
  getMapListHeight,
  getMapListLayout,
  MAP_LIST_FIGMA,
  MAP_LIST_MIN,
} from '@shared/ui/templates/mapListLayout';
import { getSafeTop } from '@shared/ui/templates/screenLayout';

// Paradas de la ruta: 8 paradas.
const ROWS = 8;
const getAvailable = (height: number, insetTop: number, insetBottom: number) =>
  height - getSafeTop(insetTop) - getMapListBottom(insetBottom);

describe('getMapListLayout', () => {
  it('393 × 852 con los márgenes del Figma (54 y 24): sus medidas exactas', () => {
    // getSafeTop(46) = 54; abajo, 12 de margen y 12 de aire de la lista.
    expect(getAvailable(852, 46, 0)).toBe(786);
    expect(getMapListHeight(MAP_LIST_FIGMA, ROWS)).toBe(784);
    expect(getMapListLayout(786, ROWS)).toEqual({ gap: 14, mapHeight: 150, rowHeight: 64 });
  });

  it('393 × 852 con barra de estado de 24 y gestos: también las del Figma', () => {
    expect(getMapListLayout(getAvailable(852, 24, 24), ROWS)).toEqual(MAP_LIST_FIGMA);
  });

  it('393 × 852 con áreas seguras mayores: ceden las separaciones y el mapa, no las filas', () => {
    expect(getMapListLayout(getAvailable(852, 34, 48), ROWS)).toEqual({ gap: 10, mapHeight: 139, rowHeight: 64 });
    expect(getMapListLayout(getAvailable(852, 59, 34), ROWS)).toEqual({ gap: 10, mapHeight: 128, rowHeight: 64 });
  });

  it('360 × 800 con 34 de barra de estado y 3 botones: todo cabe sin llegar a la fila mínima', () => {
    const available = getAvailable(800, 34, 48);
    const layout = getMapListLayout(available, ROWS);
    expect(available).toBe(710);
    expect(layout).toMatchObject({ gap: 10, mapHeight: 110 });
    expect(layout.rowHeight).toBeCloseTo(60.71, 2);
    expect(getMapListHeight(layout, ROWS)).toBeCloseTo(available - 1);
  });

  it('cede en orden: separaciones, mapa y filas', () => {
    expect(getMapListLayout(784, ROWS)).toEqual(MAP_LIST_FIGMA);
    expect(getMapListLayout(779, ROWS)).toEqual({ gap: 12, mapHeight: 150, rowHeight: 64 });
    expect(getMapListLayout(753, ROWS)).toEqual({ gap: 10, mapHeight: 130, rowHeight: 64 });
    expect(getMapListLayout(698, ROWS)).toEqual({ gap: 10, mapHeight: 110, rowHeight: 59 });
  });

  it('en toda altura desde la mínima hasta la del Figma, cabe', () => {
    for (let available = getMapListHeight(MAP_LIST_MIN, ROWS) + 1; available <= 800; available++) {
      expect(getMapListHeight(getMapListLayout(available, ROWS), ROWS)).toBeLessThanOrEqual(available + 1e-6);
    }
  });

  it('si ni con los mínimos cabe, se queda en ellos (la lista se desplaza)', () => {
    expect(getMapListHeight(MAP_LIST_MIN, ROWS)).toBe(662);
    expect(getMapListLayout(getAvailable(600, 34, 48), ROWS)).toEqual(MAP_LIST_MIN);
  });

  it('con letra grande cuenta el alto de la última fila', () => {
    const layout = getMapListLayout(710, ROWS, 1.3);
    expect(getMapListHeight(layout, ROWS, 1.3)).toBeCloseTo(709);
  });

  it('sin filas o con una, no divide para cero', () => {
    expect(getMapListLayout(100, 0)).toEqual({ ...MAP_LIST_MIN, rowHeight: 64 });
    expect(getMapListLayout(100, 1)).toEqual({ ...MAP_LIST_MIN, rowHeight: 64 });
  });
});
