// Cálculos de HeroDetailTemplate: cuánto mide el hero para que lo demás se vea completo.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.

// Medidas del Figma (Estudiante/Detalle de ruta).
export const HERO_HEIGHT = 300;
export const HERO_GAP = 18;
/** Aire bajo la acción. Si el área segura es mayor, manda ella. */
export const HERO_BOTTOM_MIN = 24;
// Mínimos propios, para pantallas bajas.
export const HERO_MIN_HEIGHT = 180;
export const HERO_MIN_GAP = 12;
// Margen por el redondeo a píxeles: sin él, un contenido ajustado al límite podría desplazarse.
const ROUNDING_MARGIN = 1;
// Horizontal, que no está en el Figma: la columna de texto mide lo que la pantalla del Figma.
const SIDE_COLUMN_WIDTH = 393;

export type HeroDetailLayout = { heroHeight: number; gap: number };

/**
 * `availableHeight`: el de la pantalla sin el espacio de abajo. `contentHeight`: los bloques y la acción, sin las
 * separaciones. `gapCount`: cuántas separaciones hay, contando la del hero y la de la acción.
 * Si falta alto, primero bajan las separaciones y después el hero. En sus mínimos, el centro se desplaza.
 */
export function getHeroDetailLayout(availableHeight: number, contentHeight: number, gapCount: number): HeroDetailLayout {
  const freeHeight = availableHeight - contentHeight - ROUNDING_MARGIN;
  const gap = Math.min(Math.max((freeHeight - HERO_HEIGHT) / gapCount, HERO_MIN_GAP), HERO_GAP);
  const heroHeight = Math.min(Math.max(freeHeight - gap * gapCount, HERO_MIN_HEIGHT), HERO_HEIGHT);
  return { heroHeight, gap };
}

/** Horizontal: ancho de la columna de texto, con el área segura de su lado y sin pasar de la mitad de la pantalla. */
export function getSideColumnWidth(screenWidth: number, insetRight: number): number {
  return Math.min(SIDE_COLUMN_WIDTH + insetRight, Math.round(screenWidth / 2));
}
