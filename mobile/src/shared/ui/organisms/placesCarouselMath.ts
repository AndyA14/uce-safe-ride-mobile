// Ancho de cada parada de PlacesCarousel. Lógica pura: no importa el tema ni componentes.

// Medidas del Figma: 3 paradas de 107 con 10 de separación llenan 342 (3 × 107 + 2 × 10 = 341).
export const PLACE_ITEM_MAX_WIDTH = 107;
export const PLACE_ITEMS_GAP = 10; // no hay token para 10
export const VISIBLE_PLACES = 3;

/**
 * Desviación: en el Figma cada parada mide 107 fijo. Aquí mide min(107, (ancho - 2 × 10) / 3):
 * con 342 o más queda igual que el Figma; con menos se encoge para que quepan 3 completas;
 * con más de 3 paradas el carrusel se sigue desplazando.
 * Si el ancho aún no se midió o no es válido (0, negativo, NaN, Infinity), o no alcanza ni para las
 * separaciones, devuelve 107 (valor seguro).
 */
export function getPlaceItemWidth(containerWidth: number): number {
  if (!Number.isFinite(containerWidth) || containerWidth <= 0) return PLACE_ITEM_MAX_WIDTH;
  const fitted = (containerWidth - PLACE_ITEMS_GAP * (VISIBLE_PLACES - 1)) / VISIBLE_PLACES;
  return fitted > 0 ? Math.min(PLACE_ITEM_MAX_WIDTH, fitted) : PLACE_ITEM_MAX_WIDTH;
}
