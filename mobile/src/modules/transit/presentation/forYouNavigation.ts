// Qué abre cada tarjeta de "Para ti". Lógica pura, sin React Native ni el tema, para poder probarla.

export type ForYouCard = { section: 'mostUsed'; index: number } | { section: 'recommended' };

/**
 * Como en el Figma: la primera de "Tus más usadas" (Ruta Norte) abre Paradas de la ruta; las demás (Ruta Sur) y la
 * recomendada (Ruta Valles), el detalle. Depende del lugar de la tarjeta, no de la ruta.
 */
export function getForYouDestination(card: ForYouCard): 'stops' | 'detail' {
  return card.section === 'mostUsed' && card.index === 0 ? 'stops' : 'detail';
}
