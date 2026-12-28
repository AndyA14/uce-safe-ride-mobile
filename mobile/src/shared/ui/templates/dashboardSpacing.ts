// Separación vertical entre los bloques de DashboardTemplate en vertical.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.
//
// Desviación del Figma: allí la separación es siempre 16. En pantallas bajas (360 × 800) el último bloque quedaba
// casi pegado a la BottomNav, así que las separaciones se compactan, todas por igual.
import { hasHiddenContent } from './screenLayout';

/** Separación del Figma (= spacing.lg). */
export const BLOCK_GAP = 16;
// Mínimo acordado, no está en el Figma.
export const BLOCK_GAP_COMPACT = 10;
// Aire mínimo sobre la BottomNav para no compactar. En el Figma son 50.
export const MIN_AIR = 16;

export type DashboardSpacing = {
  /** Va entre los bloques y también encima del primero, bajo el TopBar. */
  gap: number;
  /** Si ni compactado cabe y hay que desplazar el contenido. */
  canScroll: boolean;
};

/**
 * `blockHeights`: alto de cada bloque; undefined si falta medirlo. `availableHeight`: del TopBar a la BottomNav.
 * Si no hay al menos MIN_AIR con la separación del Figma, usa la compacta, que deja el mayor aire posible.
 * Si tampoco así cabe, se desplaza y vuelve la del Figma: compactar ya no evitaría el scroll.
 */
export function getDashboardSpacing(
  blockHeights: (number | undefined)[],
  availableHeight: number | undefined,
): DashboardSpacing {
  let blocksHeight = 0;
  for (const height of blockHeights) {
    if (height === undefined) return { gap: BLOCK_GAP, canScroll: false };
    blocksHeight += height;
  }
  const getContentHeight = (gap: number) => blocksHeight + gap * blockHeights.length;

  if (!hasHiddenContent(getContentHeight(BLOCK_GAP) + MIN_AIR, availableHeight)) {
    return { gap: BLOCK_GAP, canScroll: false };
  }
  return hasHiddenContent(getContentHeight(BLOCK_GAP_COMPACT), availableHeight)
    ? { gap: BLOCK_GAP, canScroll: true }
    : { gap: BLOCK_GAP_COMPACT, canScroll: false };
}
