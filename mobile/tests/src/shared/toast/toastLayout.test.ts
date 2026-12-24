import {
  TOAST_DURATION_MS,
  UNDO_TOAST_DURATION_MS,
  getToastBottom,
  getToastMaxWidth,
  getUndoToastBottom,
  getUndoToastWidth,
} from '@shared/toast/toastLayout';

describe('posición', () => {
  it('con inset menor que 34, el Toast queda 18 sobre la BottomNav (68 + 34 + 18)', () => {
    expect(getToastBottom(0)).toBe(120);
    expect(getToastBottom(34)).toBe(120);
  });

  it('con inset mayor que 34, el Toast sube con la BottomNav', () => {
    expect(getToastBottom(44)).toBe(130);
  });

  it('el UndoToast queda a 112 del borde, como en el Figma', () => {
    expect(getUndoToastBottom(0)).toBe(112);
    expect(getUndoToastBottom(34)).toBe(112);
  });

  it('con inset mayor que 34, el UndoToast también sube', () => {
    expect(getUndoToastBottom(44)).toBe(122);
  });
});

describe('ancho', () => {
  it('el Toast no pasa del ancho de la pantalla menos 40', () => {
    expect(getToastMaxWidth(393)).toBe(353);
    expect(getToastMaxWidth(360)).toBe(320);
  });

  it('con una pantalla menor que 40 el ancho máximo es 0', () => {
    expect(getToastMaxWidth(30)).toBe(0);
  });

  it('el UndoToast mide 345 en 393 y en pantallas anchas', () => {
    expect(getUndoToastWidth(393)).toBe(345);
    expect(getUndoToastWidth(800)).toBe(345);
  });

  it('en pantallas angostas el UndoToast deja 24 por lado', () => {
    expect(getUndoToastWidth(360)).toBe(312);
  });
});

describe('duración', () => {
  it('el Toast dura 3 s y el UndoToast 5 s', () => {
    expect(TOAST_DURATION_MS).toBe(3000);
    expect(UNDO_TOAST_DURATION_MS).toBe(5000);
  });
});
