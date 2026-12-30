// Encuadre del mapa de Paradas de la ruta. Lógica pura, sin React Native ni el tema, para poder probarla.

/** Medida del Figma: distancia de la insignia "Bus 12 en vivo" a los bordes de la tarjeta. */
export const BADGE_OFFSET = 12;
// No están en el Figma, que recorta el mapa sin mostrar el bus.
/** Aire mínimo entre la insignia y el halo del bus. */
export const BADGE_AIR = 8;
// Abajo se deja más: la parada del estudiante es lo último del tramo y el halo del bus (radio 36) llega hasta ella.
const PADDING_TOP = 4;
const PADDING_BOTTOM = 28;

/**
 * Lo que la cámara no usa. La franja izquierda, del ancho de la insignia, queda libre a todo lo alto: el tramo se centra
 * en el resto. En una tarjeta de 110 no hay alto para poner el bus (72) debajo de la insignia, así que va a su lado.
 */
export function getStopsMapPadding(badgeWidth: number): { top: number; bottom: number; left: number } {
  return { top: PADDING_TOP, bottom: PADDING_BOTTOM, left: BADGE_OFFSET + badgeWidth + BADGE_AIR };
}
