import { getDashboardSpacing } from '@shared/ui/templates/dashboardSpacing';
import { getSafeTop, getScreenInsets } from '@shared/ui/templates/screenLayout';

// Estudiante/Inicio: hero, paradas y accesos (66 + 10 + 66).
const HOME_BLOCKS = [232, 156, 142];
const TITLE = 68;
const BOTTOM_NAV = 68;

const getAvailable = (height: number, insetTop: number, insetBottom: number) =>
  height - getSafeTop(insetTop) - TITLE - BOTTOM_NAV - getScreenInsets(insetTop, insetBottom).bottom;

// Espacio que queda entre el último bloque y la BottomNav.
const getAir = (available: number, gap: number) =>
  available - HOME_BLOCKS.reduce((total, height) => total + height + gap, 0);

describe('getDashboardSpacing', () => {
  it('360 × 800, barra de estado 24 y 3 botones de 48: baja a 10 y quedan 24 de aire', () => {
    const available = getAvailable(800, 24, 48);
    expect(available).toBe(584);
    expect(getAir(available, 16)).toBe(6);
    expect(getDashboardSpacing(HOME_BLOCKS, available)).toEqual({ gap: 10, canScroll: false });
    expect(getAir(available, 10)).toBe(24);
  });

  it('393 × 852, áreas seguras de 59 y 34: sigue en 16, con 37 de aire', () => {
    const available = getAvailable(852, 59, 34);
    expect(available).toBe(615);
    expect(getDashboardSpacing(HOME_BLOCKS, available)).toEqual({ gap: 16, canScroll: false });
    expect(getAir(available, 16)).toBe(37);
  });

  // Los bloques suman 530: con 16 ocupan 578 y con 10, 560.
  it.each([
    [594, 16, false], // justo 16 de aire
    [593, 10, false],
    [560, 10, false], // cabe justo
    [559, 16, true], // ni compactado cabe
  ])('con %i disponibles: separación %i y scroll %s', (available, gap, canScroll) => {
    expect(getDashboardSpacing(HOME_BLOCKS, available)).toEqual({ gap, canScroll });
  });

  it('mientras falte alguna medida, la separación del Figma y sin scroll', () => {
    expect(getDashboardSpacing([232, undefined, 142], 100)).toEqual({ gap: 16, canScroll: false });
    expect(getDashboardSpacing(HOME_BLOCKS, undefined)).toEqual({ gap: 16, canScroll: false });
  });
});
