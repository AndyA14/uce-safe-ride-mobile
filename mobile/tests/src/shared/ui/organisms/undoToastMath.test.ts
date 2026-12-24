import { getCountdownFraction } from '@shared/ui/organisms/undoToastMath';

describe('getCountdownFraction', () => {
  it('la barra empieza llena y se vacía en 5 s', () => {
    expect(getCountdownFraction(0, 5000)).toBe(1);
    expect(getCountdownFraction(2500, 5000)).toBe(0.5);
    expect(getCountdownFraction(5000, 5000)).toBe(0);
  });

  it('no sale del rango de 0 a 1', () => {
    expect(getCountdownFraction(-100, 5000)).toBe(1);
    expect(getCountdownFraction(9000, 5000)).toBe(0);
  });

  it('con una duración no válida la barra queda vacía', () => {
    expect(getCountdownFraction(100, 0)).toBe(0);
    expect(getCountdownFraction(100, -1)).toBe(0);
  });
});
