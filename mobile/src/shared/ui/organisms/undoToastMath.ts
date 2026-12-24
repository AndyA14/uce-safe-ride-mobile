// Cuenta regresiva del UndoToast: cuánto de la barra queda lleno con el tiempo.
// Lógica pura: no importa el tema ni componentes, para poder probarla.

/** Parte de la barra que queda llena (de 1 a 0) a los `elapsedMs` milisegundos de `durationMs`. */
export function getCountdownFraction(elapsedMs: number, durationMs: number): number {
  if (durationMs <= 0) return 0;
  return Math.min(Math.max(1 - elapsedMs / durationMs, 0), 1);
}
