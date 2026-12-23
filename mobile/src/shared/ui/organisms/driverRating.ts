// Cuántas estrellas se rellenan en DriverCard. Lógica pura, sin tema ni componentes, para poder probarla.

/** Total de estrellas que muestra la tarjeta. */
export const STAR_COUNT = 5;

/**
 * Estrellas rellenas: la calificación redondeada (4.9 → 5, 4.4 → 4).
 * Desviación del Figma: allí las 5 están rellenas aunque la calificación sea 4.9.
 * Los valores fuera de 0 a 5 se limitan a ese rango.
 */
export function getFilledStarCount(rating: number): number {
  return Math.min(STAR_COUNT, Math.max(0, Math.round(rating)));
}
