// Cálculos de ProfileTemplate: cuánto ceden los espacios, la tarjeta y los bloques para que todo quepa sin desplazarse.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.

export type ProfileLayout = {
  /** Aire mínimo entre el último bloque y el botón. Si sobra alto, crece. */
  actionGap: number;
  /** Entre bloques, y entre la barra y la tarjeta. */
  gap: number;
  /** De 1 (medidas del Figma) a 0 (las mínimas): espacios de adentro de la tarjeta. */
  cardDensity: number;
  /** Igual, para los bloques de abajo. */
  blockDensity: number;
};

/** Cuánto alto ahorra cada parte al pasar de las medidas del Figma a las mínimas. */
export type ProfileSavings = { gapCount: number; card: number; blocks: number };

// Medidas del Figma (Estudiante/Perfil del conductor).
export const PROFILE_FIGMA: ProfileLayout = { actionGap: 48, gap: 8, cardDensity: 1, blockDensity: 1 };
// Mínimos propios, para pantallas bajas. 12 es el aire que FadingScroll pide para no desplazar.
export const PROFILE_MIN: ProfileLayout = { actionGap: 12, gap: 4, cardDensity: 0, blockDensity: 0 };
// Margen bajo el botón: el Figma lo deja a 34 del borde. Sobre una barra de botones del sistema, 8 de aire.
const BOTTOM_MIN = 34;
const NAV_AIR = 8;
// Margen por el redondeo a píxeles: sin él, un contenido ajustado al límite podría desplazarse.
const ROUNDING_MARGIN = 1;

export function getProfileBottom(insetBottom: number): number {
  return Math.max(insetBottom + NAV_AIR, BOTTOM_MIN);
}

/** Alto que el contenido (sin el aire sobre el botón) ahorra con este reparto. */
export function getContentSavings({ gap, cardDensity, blockDensity }: ProfileLayout, savings: ProfileSavings): number {
  return (
    (PROFILE_FIGMA.gap - gap) * savings.gapCount + (1 - cardDensity) * savings.card + (1 - blockDensity) * savings.blocks
  );
}

/**
 * `figmaHeight`: alto del contenido con las medidas del Figma. `availableHeight`: el que hay entre la barra y el botón.
 * Si no alcanza, ceden en orden: el aire sobre el botón, las separaciones, la tarjeta y los bloques. Si ni con los
 * mínimos cabe, se queda en ellos y el contenido se desplaza. Sin medidas, las del Figma.
 */
export function getProfileLayout(
  figmaHeight: number | undefined,
  availableHeight: number | undefined,
  savings: ProfileSavings,
): ProfileLayout {
  if (figmaHeight === undefined || availableHeight === undefined) return PROFILE_FIGMA;
  const excess = figmaHeight + PROFILE_FIGMA.actionGap - availableHeight;
  let missing = excess > 0 ? excess + ROUNDING_MARGIN : 0;

  // Baja una medida que ahorra `total` en su mínimo, y descuenta lo ahorrado.
  const shrink = (key: keyof ProfileLayout, total: number) => {
    const saved = Math.min(missing, total);
    missing -= saved;
    return total > 0 ? PROFILE_FIGMA[key] - (PROFILE_FIGMA[key] - PROFILE_MIN[key]) * (saved / total) : PROFILE_FIGMA[key];
  };

  const actionGap = shrink('actionGap', PROFILE_FIGMA.actionGap - PROFILE_MIN.actionGap);
  const gap = shrink('gap', (PROFILE_FIGMA.gap - PROFILE_MIN.gap) * savings.gapCount);
  const cardDensity = shrink('cardDensity', savings.card);
  const blockDensity = shrink('blockDensity', savings.blocks);
  return { actionGap, gap, cardDensity, blockDensity };
}
