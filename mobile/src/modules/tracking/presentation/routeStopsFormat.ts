// Textos de Paradas de la ruta. Lógica pura, sin React Native ni el tema, para poder probarla.
import type { RouteStop, RouteStops } from '../domain/routeStops';

/**
 * "Ruta Norte · 8 paradas"
 * Desviación: el Figma dice "12 paradas", pero su lista muestra 8. Aquí se cuentan las que hay.
 */
export function formatStopsTitle({ routeName, toCampus }: Pick<RouteStops, 'routeName' | 'toCampus'>): string {
  const count = toCampus.stops.length;
  return `${routeName} · ${count} ${count === 1 ? 'parada' : 'paradas'}`;
}

/** "Hacia la UCE · 06:30" y "Desde la UCE · 17:30" */
export function getDirectionLabels({
  trip,
  toCampus,
  fromCampus,
}: Pick<RouteStops, 'trip' | 'toCampus' | 'fromCampus'>): { toCampus: string; fromCampus: string } {
  const { destination } = trip.route;
  return {
    toCampus: `Hacia la ${destination} · ${toCampus.departureTime}`,
    fromCampus: `Desde la ${destination} · ${fromCampus.departureTime}`,
  };
}

/** "Tu parada · 4 esperando" en la parada actual. Las demás no llevan detalle. */
export function formatWaitingDetail({
  state,
  isMine,
  waitingCount,
}: Pick<RouteStop, 'state' | 'isMine' | 'waitingCount'>): string | undefined {
  if (state !== 'current') return undefined;
  const parts = [isMine ? 'Tu parada' : '', waitingCount === undefined ? '' : `${waitingCount} esperando`];
  return parts.filter(Boolean).join(' · ') || undefined;
}

/** "Bus 12 en vivo" */
export function formatLiveBus(busNumber: string): string {
  return `Bus ${busNumber} en vivo`;
}
