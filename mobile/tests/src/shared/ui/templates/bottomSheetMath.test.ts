import {
  SHEET_DEFAULT_INDEX,
  SHEET_SNAP_POINTS,
  clampHeight,
  clampSnapPoints,
  getMatchingSnap,
  getRevealRange,
  getSnapHeight,
  getTargetSnap,
  withMidHeight,
} from '@shared/ui/templates/bottomSheetMath';

describe('constantes', () => {
  it('3 alturas acordadas y empieza en la media', () => {
    expect(SHEET_SNAP_POINTS).toEqual([174, 352, 584]);
    expect(SHEET_SNAP_POINTS[SHEET_DEFAULT_INDEX]).toBe(352);
  });
});

describe('clampSnapPoints', () => {
  it('con espacio de sobra deja los puntos igual', () => {
    expect(clampSnapPoints([174, 352, 584], 800)).toEqual([174, 352, 584]);
  });

  it('ordena de menor a mayor', () => {
    expect(clampSnapPoints([584, 174, 352], 800)).toEqual([174, 352, 584]);
  });

  it('limita los puntos que pasan de maxHeight', () => {
    expect(clampSnapPoints([174, 352, 584], 500)).toEqual([174, 352, 500]);
  });

  it('quita los repetidos, también los que quedan iguales al limitar', () => {
    expect(clampSnapPoints([174, 174, 352], 800)).toEqual([174, 352]);
    expect(clampSnapPoints([174, 352, 584], 300)).toEqual([174, 300]);
    expect(clampSnapPoints([174, 352, 584], 150)).toEqual([150]);
  });
});

describe('getTargetSnap', () => {
  const points = [174, 352, 584];

  it('sin velocidad va al punto más cercano', () => {
    expect(getTargetSnap(200, 0, points)).toBe(174);
    expect(getTargetSnap(300, 0, points)).toBe(352);
    expect(getTargetSnap(500, 0, points)).toBe(584);
  });

  it('empujando hacia arriba (velocidad negativa) sube al siguiente', () => {
    // 360 + 1,5 × 150 = 585: más cerca de 584.
    expect(getTargetSnap(360, -1.5, points)).toBe(584);
  });

  it('empujando hacia abajo (velocidad positiva) baja al siguiente', () => {
    // 340 − 1,5 × 150 = 115: más cerca de 174.
    expect(getTargetSnap(340, 1.5, points)).toBe(174);
  });

  it('con mucha velocidad no pasa de los extremos', () => {
    expect(getTargetSnap(352, -10, points)).toBe(584);
    expect(getTargetSnap(352, 10, points)).toBe(174);
  });

  it('sin puntos se queda en la altura actual', () => {
    expect(getTargetSnap(300, 0, [])).toBe(300);
  });
});

describe('clampHeight', () => {
  it('dentro del rango no cambia', () => {
    expect(clampHeight(300, 174, 584)).toBe(300);
  });

  it('por debajo del mínimo usa el mínimo', () => {
    expect(clampHeight(100, 174, 584)).toBe(174);
  });

  it('por encima del máximo usa el máximo', () => {
    expect(clampHeight(700, 174, 584)).toBe(584);
  });

  it('en los bordes devuelve el mismo valor', () => {
    expect(clampHeight(174, 174, 584)).toBe(174);
    expect(clampHeight(584, 174, 584)).toBe(584);
  });
});

describe('getRevealRange', () => {
  it('va de la altura mínima a la media', () => {
    expect(getRevealRange(SHEET_SNAP_POINTS)).toEqual([174, 352]);
  });

  it('con una sola altura (horizontal y 1:1) no se oculta nada', () => {
    expect(getRevealRange([393])).toBeUndefined();
    expect(getRevealRange([])).toBeUndefined();
  });
});

describe('getSnapHeight', () => {
  it('da la altura del índice, o la más cercana si está fuera de rango', () => {
    expect(getSnapHeight(SHEET_SNAP_POINTS, 2)).toBe(584);
    expect(getSnapHeight(SHEET_SNAP_POINTS, -1)).toBe(174);
    expect(getSnapHeight([393], 2)).toBe(393);
    expect(getSnapHeight([], 1)).toBe(0);
  });
});

describe('withMidHeight', () => {
  it('cambia solo la altura media', () => {
    expect(withMidHeight(SHEET_SNAP_POINTS, 465)).toEqual([174, 465, 584]);
    expect(withMidHeight(SHEET_SNAP_POINTS, undefined)).toEqual(SHEET_SNAP_POINTS);
  });

  it('no pasa de la máxima ni baja de la mínima', () => {
    expect(withMidHeight([174, 352, 440], 465)).toEqual([174, 440]);
    expect(withMidHeight(SHEET_SNAP_POINTS, 100)).toEqual([174, 584]);
  });

  it('con menos de 3 alturas no cambia nada', () => {
    expect(withMidHeight([393], 465)).toEqual([393]);
    expect(withMidHeight([174, 300], 465)).toEqual([174, 300]);
  });
});

describe('getMatchingSnap', () => {
  const withAlert = [174, 465, 584];

  it('el panel pasa a la altura del mismo puesto', () => {
    expect(getMatchingSnap(352, SHEET_SNAP_POINTS, withAlert)).toBe(465);
    expect(getMatchingSnap(465, withAlert, SHEET_SNAP_POINTS)).toBe(352);
    expect(getMatchingSnap(174, SHEET_SNAP_POINTS, withAlert)).toBe(174);
    expect(getMatchingSnap(584, SHEET_SNAP_POINTS, withAlert)).toBe(584);
  });

  it('a mitad de una animación cuenta la altura más cercana', () => {
    expect(getMatchingSnap(430, withAlert, SHEET_SNAP_POINTS)).toBe(352);
  });

  it('si ya no existe ese puesto, va a la más cercana', () => {
    expect(getMatchingSnap(584, SHEET_SNAP_POINTS, [174, 440])).toBe(440);
  });
});
