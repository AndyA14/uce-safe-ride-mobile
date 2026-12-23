// Estrellas y texto de la calificación en DriverCard. Lógica pura, sin tema ni componentes, para poder probarla.

/** Total de estrellas que muestra la tarjeta. */
export const STAR_COUNT = 5;

/** true si la calificación es un número que se puede mostrar (no NaN ni Infinity). */
export function hasRating(rating: number): boolean {
  return Number.isFinite(rating);
}

/**
 * Estrellas rellenas: la calificación redondeada (4.9 → 5, 4.4 → 4).
 * Desviación del Figma: allí las 5 están rellenas aunque la calificación sea 4.9.
 * Los valores fuera de 0 a 5 se limitan a ese rango; si no es un número finito, 0.
 */
export function getFilledStarCount(rating: number): number {
  if (!hasRating(rating)) return 0;
  return Math.min(STAR_COUNT, Math.max(0, Math.round(rating)));
}

/** "128 reseñas" o, si es 1, "1 reseña". */
export function getReviewsText(reviewCount: number): string {
  return `${reviewCount} ${reviewCount === 1 ? 'reseña' : 'reseñas'}`;
}

/** Texto junto a las estrellas: "4.9 · 128 reseñas"; sin calificación válida, solo "128 reseñas". */
export function getRatingText(rating: number, reviewCount: number): string {
  const reviews = getReviewsText(reviewCount);
  return hasRating(rating) ? `${rating} · ${reviews}` : reviews;
}
