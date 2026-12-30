import {
  getHeroDetailLayout,
  getSideColumnWidth,
  HERO_BOTTOM_MIN,
} from '@shared/ui/templates/heroDetailLayout';

// Estudiante/Detalle de ruta: encabezado (24 + 8 + 34 + 8 + 18), 5 paradas de 64 y botón.
const HEADER = 92;
const CONTENT = HEADER + 5 * 64 + 56;
const GAPS = 3;

const getLayout = (height: number, insetBottom: number, content = CONTENT) =>
  getHeroDetailLayout(height - Math.max(insetBottom, HERO_BOTTOM_MIN), content, GAPS);

describe('getHeroDetailLayout', () => {
  it('sin áreas seguras, las medidas del Figma: mapa de 300 y separación de 18', () => {
    expect(getLayout(852, 0)).toEqual({ heroHeight: 300, gap: 18 });
  });

  it('393 × 852 con 34 abajo: mapa de 300, bajan un poco las separaciones', () => {
    const { heroHeight, gap } = getLayout(852, 34);
    expect(heroHeight).toBeCloseTo(300);
    expect(gap).toBeCloseTo(16.33, 1);
  });

  it('360 × 800 con 3 botones: mapa de 247 y todo cabe', () => {
    const { heroHeight, gap } = getLayout(800, 48);
    expect({ heroHeight, gap }).toEqual({ heroHeight: 247, gap: 12 });
    expect(heroHeight + CONTENT + GAPS * gap).toBeLessThanOrEqual(800 - 48);
  });

  it('360 × 800 con el título en 2 líneas (34 más): el mapa baja a 213 y todo cabe', () => {
    expect(getLayout(800, 48, CONTENT + 34)).toEqual({ heroHeight: 213, gap: 12 });
  });

  it('el mapa no baja de 180 aunque no quepa, ni pasa de 300 aunque sobre', () => {
    expect(getLayout(600, 48)).toEqual({ heroHeight: 180, gap: 12 });
    expect(getLayout(1000, 48)).toEqual({ heroHeight: 300, gap: 18 });
  });
});

describe('getSideColumnWidth', () => {
  it('393 más el área segura, sin pasar de la mitad de la pantalla', () => {
    expect(getSideColumnWidth(960, 48)).toBe(441);
    expect(getSideColumnWidth(802, 48)).toBe(401);
  });
});
