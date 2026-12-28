// Textos de los paneles de llegada y de paradas. Lógica pura, sin React Native ni el tema, para poder probarla.
import type { LiveStop, LiveTrip, StopArrival } from '../domain/liveTrip';

/** Distancia en km con un decimal y coma: "1,8 km". */
export function formatDistanceKm(meters: number): string {
  return `${(Math.max(meters, 0) / 1000).toFixed(1).replace('.', ',')} km`;
}

/** "hace N s". El mínimo es 1, como en el Figma: con datos de cada segundo no se queda en 0. */
export function formatSecondsAgo(updatedAt: number, now: number): string {
  return `hace ${Math.max(Math.floor((now - updatedAt) / 1000), 1)} s`;
}

/** "actualizado hace N s" */
export function formatUpdatedAgo(updatedAt: number, now: number): string {
  return `actualizado ${formatSecondsAgo(updatedAt, now)}`;
}

/** "Bus 12 · hacia UCE" */
export function formatBusTitle(trip: Pick<LiveTrip, 'busNumber' | 'route'>): string {
  return `Bus ${trip.busNumber} · hacia ${trip.route.destination}`;
}

/** "06:42 · a 1,8 km · actualizado hace 1 s" */
export function formatArrivalDetail(arrival: StopArrival, updatedAt: number, now: number): string {
  return [arrival.time, `a ${formatDistanceKm(arrival.distanceMeters)}`, formatUpdatedAgo(updatedAt, now)].join(' · ');
}

/** "Recorrido · 5 paradas" */
export function formatStopsTitle(stopCount: number): string {
  return `Recorrido · ${stopCount} ${stopCount === 1 ? 'parada' : 'paradas'}`;
}

/** Detalle de una parada: "Pasó 06:22", "Tu parada · en 6 min", "Llegada estimada" (la última) o "Estimado". */
export function formatStopDetail(stop: Pick<LiveStop, 'state' | 'time' | 'isMine'>, myStopEtaMinutes: number): string {
  if (stop.state === 'done') return `Pasó ${stop.time}`;
  if (stop.isMine) return `Tu parada · en ${myStopEtaMinutes} min`;
  return stop.state === 'last' ? 'Llegada estimada' : 'Estimado';
}
