// Cálculos de los avisos (Toast y UndoToast): posición, ancho y duración.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.

// Medidas del Figma (página «Pantallas · Prototipo», frames Overlay/Aviso · … y Overlay/Reserva cancelada).
// La BottomNav mide 68 de alto y queda a max(inset inferior, 34) del borde (como en las plantillas).
const BOTTOM_NAV_HEIGHT = 68;
const SCREEN_BOTTOM_MIN = 34;
// Toast: su borde inferior queda 18 por encima de la BottomNav.
const TOAST_GAP_ABOVE_NAV = 18;
// UndoToast: en el Figma su borde inferior está a 112 del borde de la pantalla,
// es decir 10 por encima de la BottomNav (112 − 34 − 68).
const UNDO_TOAST_GAP_ABOVE_NAV = 10;

// Desviación del Figma: el Toast no pasa del ancho de la pantalla menos 20 por lado,
// y el texto largo pasa a 2 líneas («Documentos al día…» mide 396, más que la pantalla de 393).
const TOAST_SIDE_MARGIN = 20;
// UndoToast: 345 de ancho (393 − 24 × 2); en pantallas más angostas deja 24 por lado.
const UNDO_TOAST_WIDTH = 345;
const UNDO_TOAST_SIDE_MARGIN = 24;

// No está en el Figma (no define duración ni animación): el Toast se va solo a los 3 s
// y entra y sale con una animación corta.
export const TOAST_DURATION_MS = 3000;
export const TOAST_ANIMATION_MS = 150;
// La barra del UndoToast se vacía en 5 s; al terminar, el aviso se va.
export const UNDO_TOAST_DURATION_MS = 5000;

// Borde superior de la BottomNav, medido desde el borde inferior de la pantalla.
function getNavTop(insetBottom: number): number {
  return BOTTOM_NAV_HEIGHT + Math.max(insetBottom, SCREEN_BOTTOM_MIN);
}

/** Distancia del borde inferior del Toast al borde inferior de la pantalla. */
export function getToastBottom(insetBottom: number): number {
  return getNavTop(insetBottom) + TOAST_GAP_ABOVE_NAV;
}

/** Distancia del borde inferior del UndoToast al borde inferior de la pantalla (112 en el Figma). */
export function getUndoToastBottom(insetBottom: number): number {
  return getNavTop(insetBottom) + UNDO_TOAST_GAP_ABOVE_NAV;
}

/** Ancho máximo del Toast: el resto depende del texto. */
export function getToastMaxWidth(windowWidth: number): number {
  return Math.max(windowWidth - TOAST_SIDE_MARGIN * 2, 0);
}

/** Ancho del UndoToast. */
export function getUndoToastWidth(windowWidth: number): number {
  return Math.max(Math.min(UNDO_TOAST_WIDTH, windowWidth - UNDO_TOAST_SIDE_MARGIN * 2), 0);
}
