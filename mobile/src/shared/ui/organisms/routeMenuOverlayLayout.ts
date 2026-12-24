// Ancho del contenido de RouteMenuOverlay (tarjeta y menú).
// Lógica pura: no importa el tema ni componentes, para poder probarla.

// Margen lateral del Figma: tarjeta y menú de 345 en 393.
const CONTENT_MARGIN_HORIZONTAL = 24;
// Desviación del Figma (solo define vertical): mismo tope que las plantillas
// (CONTENT_MAX_WIDTH de templates/screenLayout; un organismo no importa de las plantillas).
const CONTENT_MAX_WIDTH = 480;

/** Ancho de la tarjeta y el menú: la ventana menos 24 por lado, sin pasar de 480. */
export function getRouteMenuContentWidth(windowWidth: number): number {
  return Math.min(Math.max(windowWidth - CONTENT_MARGIN_HORIZONTAL * 2, 0), CONTENT_MAX_WIDTH);
}
