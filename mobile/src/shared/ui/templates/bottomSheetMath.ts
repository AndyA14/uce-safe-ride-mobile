// Cálculos del BottomSheet: alturas de anclaje, a cuál ir al soltar y límites del arrastre.
// Lógica pura, sin React Native ni el tema, para poder probarla con Jest.

// No está en el Figma cuáles son las 3 alturas: el prototipo usa 174, 352, 445, 465 y 584,
// y se acordaron 174 (colapsado), 352 (medio) y 584 (expandido).
export const SHEET_SNAP_POINTS = [174, 352, 584];
// Empieza en la altura media.
export const SHEET_DEFAULT_INDEX = 1;

// Al soltar, se proyecta dónde quedaría el panel si siguiera 150 ms a la velocidad del dedo.
// Así un gesto rápido llega al siguiente punto aunque el dedo no haya recorrido toda la distancia.
const PROJECTION_MS = 150;

// Ordena de menor a mayor, limita cada punto a maxHeight y quita los repetidos.
export function clampSnapPoints(points: readonly number[], maxHeight: number): number[] {
  const clamped = [...points].sort((a, b) => a - b).map((point) => Math.min(point, maxHeight));
  return clamped.filter((point, index) => index === 0 || point !== clamped[index - 1]);
}

// Altura de un índice. Fuera de rango usa la más cercana; sin puntos, 0.
export function getSnapHeight(points: readonly number[], index: number): number {
  return points[clampHeight(index, 0, points.length - 1)] ?? 0;
}

// Punto más cercano a la altura proyectada. velocityY (px/ms) es positiva cuando el dedo baja,
// es decir, cuando el panel se achica. Sin puntos, se queda en la altura actual.
export function getTargetSnap(currentHeight: number, velocityY: number, points: readonly number[]): number {
  if (points.length === 0) return currentHeight;
  const projected = currentHeight - velocityY * PROJECTION_MS;
  return points.reduce((closest, point) =>
    Math.abs(point - projected) < Math.abs(closest - projected) ? point : closest,
  );
}

// No está en el Figma: alturas entre las que aparece con fundido el contenido que se oculta en la mínima:
// invisible en la primera y completo en la segunda (la media), para que media y máxima no cambien.
// Con una sola altura (horizontal y 1:1) no hay nada que ocultar.
export function getRevealRange(points: readonly number[]): [number, number] | undefined {
  return points.length >= 2 ? [points[0], points[1]] : undefined;
}

export function clampHeight(height: number, min: number, max: number): number {
  return Math.min(Math.max(height, min), max);
}
