// Estado de cada parada según la posición del bus sobre la ruta.
// Lógica pura, sin React ni mapas, para poder probarla.
import type { LiveStopState } from './liveTrip';

/**
 * `stopMeters`: distancia de cada parada al inicio de la ruta, en orden. `busMeters`: la del bus.
 * - done: el bus ya llegó o pasó.
 * - current: la siguiente parada del bus.
 * - next: las que vienen después.
 * - last: el final de la ruta, mientras el bus no llegue (también si es la siguiente).
 */
export function getStopStates(stopMeters: number[], busMeters: number): LiveStopState[] {
  const current = stopMeters.findIndex((meters) => meters > busMeters);
  return stopMeters.map((meters, index) => {
    if (meters <= busMeters) return 'done';
    if (index === stopMeters.length - 1) return 'last';
    return index === current ? 'current' : 'next';
  });
}
