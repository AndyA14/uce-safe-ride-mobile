import {
  getFormDensity,
  getFormSavings,
  getFormSpacing,
  getRevealOffset,
  getSizeWithoutKeyboard,
} from '@shared/ui/templates/formSpacing';

describe('getFormSpacing y getFormSavings', () => {
  it('va de los mínimos a los del Figma', () => {
    expect(getFormSpacing(1)).toEqual({ top: 14, block: 14, bottom: 20 });
    expect(getFormSpacing(0)).toEqual({ top: 4, block: 8, bottom: 12 });
  });

  it('el ahorro cuenta una separación menos que bloques', () => {
    expect(getFormSavings(1)).toBe(18);
    expect(getFormSavings(3)).toBe(30);
  });
});

describe('getFormDensity', () => {
  it.each([
    [500, 500, 1], // cabe justo
    [540, 500, 0.18], // 41 de 50, con 1 de margen
    [600, 500, 0], // ni compactado cabe
  ])('contenido de %i en %i: %p', (figmaHeight, available, density) => {
    expect(getFormDensity(figmaHeight, available, 50)).toBeCloseTo(density);
  });

  it('sin medidas, la del Figma', () => {
    expect(getFormDensity(undefined, 500, 50)).toBe(1);
    expect(getFormDensity(500, undefined, 50)).toBe(1);
  });
});

describe('getSizeWithoutKeyboard', () => {
  const full = { width: 360, height: 590 };

  it('ignora el alto menor del teclado, pero no uno mayor', () => {
    expect(getSizeWithoutKeyboard(undefined, full)).toBe(full);
    expect(getSizeWithoutKeyboard(full, { width: 360, height: 300 })).toBe(full);
    expect(getSizeWithoutKeyboard(full, { width: 360, height: 610 })).toEqual({ width: 360, height: 610 });
  });

  it('al girar cambia el ancho y toma la medida nueva', () => {
    expect(getSizeWithoutKeyboard(full, { width: 480, height: 236 })).toEqual({ width: 480, height: 236 });
  });
});

describe('getRevealOffset', () => {
  it('no mueve un campo que ya se ve', () => {
    expect(getRevealOffset({ y: 40, height: 56 }, 0, 200, 12)).toBeUndefined();
  });

  it('sube lo justo si quedó tapado abajo, o vuelve si quedó arriba', () => {
    expect(getRevealOffset({ y: 140, height: 56 }, 0, 150, 12)).toBe(58);
    expect(getRevealOffset({ y: 40, height: 56 }, 90, 200, 12)).toBe(40);
  });

  it('si no cabe entero, lo muestra desde arriba', () => {
    expect(getRevealOffset({ y: 140, height: 56 }, 0, 30, 12)).toBe(140);
  });
});
