import { getPlaceItemWidth } from '@shared/ui/organisms/placesCarouselMath';

describe('getPlaceItemWidth', () => {
  it('con 342 queda igual que el Figma', () => {
    expect(getPlaceItemWidth(342)).toBe(107);
  });

  it('con menos de 341 se encoge para que quepan 3', () => {
    expect(getPlaceItemWidth(328)).toBeCloseTo(102.67, 2);
  });

  it('con un contenedor muy grande no pasa de 107', () => {
    expect(getPlaceItemWidth(800)).toBe(107);
  });

  it('con un ancho no válido usa 107', () => {
    for (const width of [0, -50, Number.NaN, Number.POSITIVE_INFINITY]) {
      expect(getPlaceItemWidth(width)).toBe(107);
    }
  });
});
