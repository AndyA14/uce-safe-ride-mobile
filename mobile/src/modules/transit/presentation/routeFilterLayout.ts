// Espacios de Filtrar rutas. Lógica pura, sin React Native ni el tema, para poder probarla.
// Verticales: según la densidad de FormTemplate, de 1 (Figma) a 0 (mínimos propios).
// Horizontales: según el ancho de la pantalla, nunca según la densidad.

export type RouteFilterSpacing = {
  cardPadding: number;
  /** Entre los dos campos. */
  fieldsGap: number;
  /** Entre el título, el segmentado, los chips y las filas. */
  optionsGap: number;
  /** Relleno de las filas, arriba y abajo. */
  rowPadding: number;
};

const FIGMA: RouteFilterSpacing = { cardPadding: 16, fieldsGap: 10, optionsGap: 10, rowPadding: 14 };
// 10 es el relleno normal de ListItem, el de Inicio.
const COMPACT: RouteFilterSpacing = { cardPadding: 12, fieldsGap: 8, optionsGap: 6, rowPadding: 10 };

/** Veces que cada espacio aparece en vertical: 6 opciones (5 separaciones) y 3 filas. */
const TIMES: RouteFilterSpacing = { cardPadding: 2, fieldsGap: 1, optionsGap: 5, rowPadding: 6 };
const KEYS = Object.keys(TIMES) as (keyof RouteFilterSpacing)[];

/** Alto que se ahorra entre densidad 1 y 0. */
export const ROUTE_FILTER_SAVINGS = KEYS.reduce((sum, key) => sum + TIMES[key] * (FIGMA[key] - COMPACT[key]), 0);

export function getRouteFilterSpacing(density: number): RouteFilterSpacing {
  const mix = (key: keyof RouteFilterSpacing) => COMPACT[key] + (FIGMA[key] - COMPACT[key]) * density;
  return {
    cardPadding: mix('cardPadding'),
    fieldsGap: mix('fieldsGap'),
    optionsGap: mix('optionsGap'),
    rowPadding: mix('rowPadding'),
  };
}

// Desviación del Figma (393 de ancho): en 360, los 3 chips con separación de 8 miden 316 y hay 312, y a "Pasa por mi
// facultad" le falta 1 para caber en una línea.
const NARROW_MAX_WIDTH = 365;

export function getRouteFilterWidths(screenWidth: number): { chipsGap: number; rowPaddingHorizontal: number } {
  return screenWidth < NARROW_MAX_WIDTH
    ? { chipsGap: 4, rowPaddingHorizontal: 12 }
    : { chipsGap: 8, rowPaddingHorizontal: 14 };
}
