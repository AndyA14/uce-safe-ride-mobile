// Cálculos de FormTemplate: cuánto se compactan los espacios para que el formulario quepa sin desplazarse.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.
//
// La densidad va de 1 (espacios del Figma) a 0 (los mínimos). Los mínimos no están en el Figma.
import { hasHiddenContent } from './screenLayout';

export type FormSpacing = {
  /** Bajo el TopBar, que ya trae 10 de aire propio. */
  top: number;
  /** Entre bloques. */
  block: number;
  /** Entre el último bloque y la acción. También es el alto del desvanecimiento. */
  bottom: number;
};

// Medidas del Figma (Estudiante / Filtrar rutas).
const FIGMA: FormSpacing = { top: 14, block: 14, bottom: 20 };
const COMPACT: FormSpacing = { top: 4, block: 8, bottom: 12 };
// Margen por el redondeo a píxeles: sin él, un contenido ajustado al límite podría desplazarse.
const ROUNDING_MARGIN = 1;

export function getFormSpacing(density: number): FormSpacing {
  const mix = (key: keyof FormSpacing) => COMPACT[key] + (FIGMA[key] - COMPACT[key]) * density;
  return { top: mix('top'), block: mix('block'), bottom: mix('bottom') };
}

/** Alto que ahorran los espacios de la plantilla entre densidad 1 y 0. */
export function getFormSavings(blockCount: number): number {
  const gaps = Math.max(blockCount - 1, 0);
  return FIGMA.top - COMPACT.top + (FIGMA.block - COMPACT.block) * gaps + FIGMA.bottom - COMPACT.bottom;
}

/**
 * Densidad mayor con la que el contenido cabe. `figmaHeight`: su alto con densidad 1. `savings`: lo que baja con 0.
 * Si ni con 0 cabe se queda en 0 y hay que desplazar: así se ve lo más posible. Sin medidas, 1.
 */
export function getFormDensity(
  figmaHeight: number | undefined,
  availableHeight: number | undefined,
  savings: number,
): number {
  if (figmaHeight === undefined || availableHeight === undefined) return 1;
  if (!hasHiddenContent(figmaHeight, availableHeight)) return 1;
  return Math.max(1 - (figmaHeight - availableHeight + ROUNDING_MARGIN) / savings, 0);
}

export type Size = { width: number; height: number };

/** El teclado reduce el alto pero no el ancho: se conserva el mayor alto, para que los espacios no salten al abrirlo. */
export function getSizeWithoutKeyboard(previous: Size | undefined, next: Size): Size {
  return previous?.width === next.width && previous.height >= next.height ? previous : next;
}

/** Hasta dónde desplazar para ver un campo entero, con `air` debajo. undefined si ya se ve. */
export function getRevealOffset(
  field: { y: number; height: number },
  scrollY: number,
  visibleHeight: number,
  air: number,
): number | undefined {
  if (field.y < scrollY) return field.y;
  const offset = field.y + field.height + air - visibleHeight;
  // Si el campo no cabe entero, se ve desde arriba.
  return offset > scrollY ? Math.min(offset, field.y) : undefined;
}
