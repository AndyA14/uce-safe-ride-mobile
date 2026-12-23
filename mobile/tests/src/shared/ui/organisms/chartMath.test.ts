import {
  getBarHeights,
  getHighlightIndex,
  getSparklinePoints,
  toPolylinePoints,
} from '@shared/ui/organisms/chartMath';

describe('getSparklinePoints', () => {
  it('reparte los puntos de punta a punta y pone el máximo arriba y el mínimo abajo', () => {
    expect(getSparklinePoints([0, 10, 5], 100, 18, 4)).toEqual([
      { x: 0, y: 22 },
      { x: 50, y: 4 },
      { x: 100, y: 13 },
    ]);
  });

  it.each([[[]], [[7]], [[3, 3, 3]]])('con %p dibuja una línea plana a media altura', (values) => {
    expect(getSparklinePoints(values, 100, 18, 4)).toEqual([
      { x: 0, y: 13 },
      { x: 100, y: 13 },
    ]);
  });
});

describe('toPolylinePoints', () => {
  it('une los puntos como "x,y x,y"', () => {
    expect(
      toPolylinePoints([
        { x: 0, y: 22 },
        { x: 50, y: 4 },
      ]),
    ).toBe('0,22 50,4');
  });
});

describe('getBarHeights', () => {
  it('la barra mayor mide el máximo y las demás son proporcionales', () => {
    expect(getBarHeights([50, 100, 25], 98, 4)).toEqual([49, 98, 24.5]);
  });

  it('nunca baja de la altura mínima (valor 0 o muy pequeño)', () => {
    expect(getBarHeights([0, 1, 100], 98, 4)).toEqual([4, 4, 98]);
  });

  it('si todos son 0, todas miden la altura mínima', () => {
    expect(getBarHeights([0, 0], 98, 4)).toEqual([4, 4]);
  });
});

describe('getHighlightIndex', () => {
  it('por defecto destaca la de mayor valor (la primera si hay empate)', () => {
    expect(getHighlightIndex([3, 9, 9, 1])).toBe(1);
  });

  it('usa highlightIndex si está dentro de la serie', () => {
    expect(getHighlightIndex([3, 9, 1], 2)).toBe(2);
  });

  it.each([-1, 3])('ignora highlightIndex fuera de la serie (%i)', (index) => {
    expect(getHighlightIndex([3, 9, 1], index)).toBe(1);
  });

  it('con la serie vacía devuelve -1', () => {
    expect(getHighlightIndex([])).toBe(-1);
  });
});
