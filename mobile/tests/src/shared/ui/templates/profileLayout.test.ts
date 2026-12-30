import {
  getContentSavings,
  getProfileBottom,
  getProfileLayout,
  PROFILE_FIGMA,
  PROFILE_MIN,
} from '@shared/ui/templates/profileLayout';
import { getSafeTop } from '@shared/ui/templates/screenLayout';

// Perfil del conductor: tarjeta 288 (258 como mínimo), título 12, viaje 140, privacidad 32 y reseña 84 (72).
const SAVINGS = { gapCount: 5, card: 30, blocks: 12 };
const CONTENT_393 = 288 + 12 + 140 + 32 + 84 + 5 * 8;
// A 312 de ancho, los datos del viaje no caben en una línea (300 en 272): su tarjeta mide 160.
const CONTENT_360 = CONTENT_393 + 20;
const TOP_BAR = 64;
const BUTTON = 56;

const getAvailable = (height: number, insetTop: number, insetBottom: number) =>
  height - getSafeTop(insetTop) - TOP_BAR - BUTTON - getProfileBottom(insetBottom);
const getUsedHeight = (content: number, available: number) => {
  const layout = getProfileLayout(content, available, SAVINGS);
  return content - getContentSavings(layout, SAVINGS) + layout.actionGap;
};

describe('getProfileLayout', () => {
  it('393 × 852 con los márgenes del Figma (54 y 34): sus medidas exactas', () => {
    const available = getAvailable(852, 46, 0);
    expect(available).toBe(CONTENT_393 + 48);
    expect(getProfileLayout(CONTENT_393, available, SAVINGS)).toEqual(PROFILE_FIGMA);
  });

  it('393 × 852 con gestos: las del Figma', () => {
    expect(getProfileLayout(CONTENT_393, getAvailable(852, 24, 24), SAVINGS)).toEqual(PROFILE_FIGMA);
  });

  it('393 × 852 con áreas seguras mayores: solo baja el aire sobre el botón', () => {
    expect(getProfileLayout(CONTENT_393, getAvailable(852, 34, 48), SAVINGS)).toEqual({ ...PROFILE_FIGMA, actionGap: 37 });
    expect(getProfileLayout(CONTENT_393, getAvailable(852, 59, 34), SAVINGS)).toEqual({ ...PROFILE_FIGMA, actionGap: 26 });
  });

  it('360 × 800 con 34 de barra de estado y 3 botones: todo cabe, con la tarjeta en 261 y la reseña entera', () => {
    const available = getAvailable(800, 34, 48);
    const layout = getProfileLayout(CONTENT_360, available, SAVINGS);
    expect(available).toBe(582);
    expect(layout).toMatchObject({ actionGap: 12, gap: 4, blockDensity: 1 });
    expect(288 - (1 - layout.cardDensity) * SAVINGS.card).toBeCloseTo(261);
    expect(getUsedHeight(CONTENT_360, available)).toBeCloseTo(available - 1);
  });

  it('cede en orden: aire sobre el botón, separaciones, tarjeta y bloques', () => {
    const full = CONTENT_360 + 48;
    const getLayout = (missing: number) => getProfileLayout(CONTENT_360, full - missing, SAVINGS);
    expect(getLayout(0)).toEqual(PROFILE_FIGMA);
    expect(getLayout(35)).toEqual({ ...PROFILE_FIGMA, actionGap: 12 });
    expect(getLayout(45)).toEqual({ actionGap: 12, gap: 6, cardDensity: 1, blockDensity: 1 });
    expect(getLayout(70)).toEqual({ actionGap: 12, gap: 4, cardDensity: 0.5, blockDensity: 1 });
    expect(getLayout(91)).toEqual({ actionGap: 12, gap: 4, cardDensity: 0, blockDensity: 0.5 });
  });

  it('en toda altura desde la mínima, cabe', () => {
    const minimum = CONTENT_360 - getContentSavings(PROFILE_MIN, SAVINGS) + PROFILE_MIN.actionGap;
    expect(minimum).toBe(566);
    for (let available = minimum + 1; available <= 700; available++) {
      expect(getUsedHeight(CONTENT_360, available)).toBeLessThanOrEqual(available + 1e-6);
    }
  });

  it('si ni con los mínimos cabe (600 × 600), se queda en ellos y el contenido se desplaza', () => {
    expect(getProfileLayout(CONTENT_393, getAvailable(600, 34, 48), SAVINGS)).toEqual(PROFILE_MIN);
  });

  it('sin medidas, las del Figma; y sin nada que ahorrar no divide para cero', () => {
    expect(getProfileLayout(undefined, 500, SAVINGS)).toEqual(PROFILE_FIGMA);
    expect(getProfileLayout(600, 100, { gapCount: 0, card: 0, blocks: 0 })).toEqual({ ...PROFILE_FIGMA, actionGap: 12 });
  });
});

describe('getProfileBottom', () => {
  it('34 como en el Figma, o 8 sobre la barra del sistema', () => {
    expect([0, 24, 34, 48].map(getProfileBottom)).toEqual([34, 34, 42, 56]);
  });
});
