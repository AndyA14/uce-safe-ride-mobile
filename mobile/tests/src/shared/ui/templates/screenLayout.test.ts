import {
  getContentWidth,
  getLandscapeTop,
  getSafeTop,
  getScreenInsets,
  hasHiddenContent,
} from '@shared/ui/templates/screenLayout';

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

describe('getSafeTop', () => {
  it('es el área segura real más 8, sin el mínimo de 54', () => {
    expect(getSafeTop(24)).toBe(32);
    expect(getSafeTop(59)).toBe(67);
    expect(getSafeTop(0)).toBe(8);
  });
});

describe('hasHiddenContent', () => {
  it('hay contenido oculto si no cabe, salvo por el redondeo a píxeles', () => {
    expect(hasHiddenContent(600, 584)).toBe(true);
    expect(hasHiddenContent(584.3, 584)).toBe(false);
    expect(hasHiddenContent(584, 584)).toBe(false);
  });

  it('sin medidas todavía, no', () => {
    expect(hasHiddenContent(undefined, 584)).toBe(false);
    expect(hasHiddenContent(600, undefined)).toBe(false);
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

  it('con fullWidth usa todo el ancho en cualquier forma', () => {
    expect(getContentWidth(390, 'portrait', true)).toBe(390);
    expect(getContentWidth(700, 'square', true)).toBe(700);
    expect(getContentWidth(1280, 'landscape', true)).toBe(1280);
  });

  it('con fullWidth en false queda igual que sin él', () => {
    expect(getContentWidth(800, 'portrait', false)).toBe(800);
    expect(getContentWidth(700, 'square', false)).toBe(480);
    expect(getContentWidth(1280, 'landscape', false)).toBe(480);
    expect(getContentWidth(400, 'square', false)).toBe(400);
  });
});

describe('horizontal', () => {
  it('empieza justo bajo la barra de estado, con 8 de mínimo', () => {
    expect(getLandscapeTop(34)).toBe(34);
    expect(getLandscapeTop(0)).toBe(8);
  });
});
