// Cálculos de la plantilla Screen: márgenes seguros arriba y abajo, y ancho del contenido.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.
import type { ScreenShape } from '@shared/theme/layout';

// Medidas del Figma (pantalla de 390 × 852).
// El primer bloque empieza a 54 del borde superior.
export const SCREEN_TOP_MIN = 54;
// La BottomNav (68 de alto) termina en y = 818 sobre 852: quedan 34 abajo.
export const SCREEN_BOTTOM_MIN = 34;

// No está en el Figma: adición acordada para 1:1 y 16:9, donde el contenido
// estirado a todo el ancho se vería mal. En vertical no se aplica.
export const CONTENT_MAX_WIDTH = 480;

export type ScreenInsets = { top: number; bottom: number };

// Usa el área segura del teléfono, pero nunca menos que el margen del Figma.
export function getScreenInsets(insetTop: number, insetBottom: number): ScreenInsets {
  return {
    top: Math.max(insetTop, SCREEN_TOP_MIN),
    bottom: Math.max(insetBottom, SCREEN_BOTTOM_MIN),
  };
}

// En vertical el contenido ocupa todo el ancho (es el diseño del Figma).
// En cuadrada y horizontal se limita a CONTENT_MAX_WIDTH.
// Con fullWidth usa todo el ancho en cualquier forma (lo usan las plantillas de dos columnas).
export function getContentWidth(windowWidth: number, shape: ScreenShape, fullWidth = false): number {
  if (fullWidth || shape === 'portrait') return windowWidth;
  return Math.min(windowWidth, CONTENT_MAX_WIDTH);
}
