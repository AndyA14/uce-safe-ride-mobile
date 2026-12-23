import { getFilledStarCount } from '@shared/ui/organisms/driverRating';

describe('getFilledStarCount', () => {
  it.each([
    [0, 0],
    [4.4, 4],
    [4.5, 5],
    [4.9, 5],
    [5, 5],
  ])('con calificación %p rellena %i estrellas', (rating, expected) => {
    expect(getFilledStarCount(rating)).toBe(expected);
  });

  it.each([
    [-1, 0],
    [7, 5],
  ])('limita %p al rango de 0 a 5 (%i estrellas)', (rating, expected) => {
    expect(getFilledStarCount(rating)).toBe(expected);
  });
});
