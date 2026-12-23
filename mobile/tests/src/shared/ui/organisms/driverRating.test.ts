import { getFilledStarCount, getRatingText, getReviewsText, hasRating } from '@shared/ui/organisms/driverRating';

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

  it.each([NaN, Infinity, -Infinity])('con %p no rellena ninguna estrella', (rating) => {
    expect(getFilledStarCount(rating)).toBe(0);
  });
});

describe('hasRating', () => {
  it.each([
    [4.9, true],
    [0, true],
    [NaN, false],
    [Infinity, false],
  ])('%p → %p', (rating, expected) => {
    expect(hasRating(rating)).toBe(expected);
  });
});

describe('getReviewsText', () => {
  it.each([
    [0, '0 reseñas'],
    [1, '1 reseña'],
    [128, '128 reseñas'],
  ])('%i → %s', (count, expected) => {
    expect(getReviewsText(count)).toBe(expected);
  });
});

describe('getRatingText', () => {
  it('muestra la calificación y las reseñas', () => {
    expect(getRatingText(4.9, 128)).toBe('4.9 · 128 reseñas');
  });

  it.each([NaN, Infinity])('con %p muestra solo las reseñas', (rating) => {
    expect(getRatingText(rating, 1)).toBe('1 reseña');
  });
});
