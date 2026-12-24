import { getContentWidth, getScreenInsets } from '@shared/ui/templates/screenLayout';

describe('getScreenInsets', () => {
  it('con insets menores que el mínimo usa 54 arriba y 34 abajo', () => {
    expect(getScreenInsets(20, 0)).toEqual({ top: 54, bottom: 34 });
  });

  it('con insets mayores que el mínimo respeta el área segura', () => {
    expect(getScreenInsets(59, 40)).toEqual({ top: 59, bottom: 40 });
  });

  it('arriba mayor y abajo menor que el mínimo', () => {
    expect(getScreenInsets(62, 10)).toEqual({ top: 62, bottom: 34 });
  });

  it('arriba menor y abajo mayor que el mínimo', () => {
    expect(getScreenInsets(24, 48)).toEqual({ top: 54, bottom: 48 });
  });
});

describe('getContentWidth', () => {
  it('en vertical usa todo el ancho, sin tope', () => {
    expect(getContentWidth(390, 'portrait')).toBe(390);
    expect(getContentWidth(800, 'portrait')).toBe(800);
  });

  it('en cuadrada no pasa de 480', () => {
    expect(getContentWidth(700, 'square')).toBe(480);
  });

  it('en horizontal no pasa de 480', () => {
    expect(getContentWidth(1280, 'landscape')).toBe(480);
  });

  it('con una ventana más angosta que 480 usa el ancho de la ventana', () => {
    expect(getContentWidth(400, 'square')).toBe(400);
    expect(getContentWidth(360, 'landscape')).toBe(360);
  });
});
