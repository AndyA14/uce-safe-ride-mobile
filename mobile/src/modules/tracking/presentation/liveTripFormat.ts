// Textos del panel de llegada. Lógica pura, sin React Native ni el tema, para poder probarla.
import type { LiveTrip, StopArrival } from '../domain/liveTrip';

/** Distancia en km con un decimal y coma: "1,8 km". */
export function formatDistanceKm(meters: number): string {
  return `${(Math.max(meters, 0) / 1000).toFixed(1).replace('.', ',')} km`;
}

/** "actualizado hace N s". El mínimo es 1, como en el Figma: con datos de cada segundo no se queda en 0. */
export function formatUpdatedAgo(updatedAt: number, now: number): string {
  return `actualizado hace ${Math.max(Math.floor((now - updatedAt) / 1000), 1)} s`;
}

/** "Bus 12 · hacia UCE" */
export function formatBusTitle(trip: Pick<LiveTrip, 'busNumber' | 'route'>): string {
  return `Bus ${trip.busNumber} · hacia ${trip.route.destination}`;
}

/** "06:42 · a 1,8 km · actualizado hace 1 s" */
export function formatArrivalDetail(arrival: StopArrival, updatedAt: number, now: number): string {
  return [arrival.time, `a ${formatDistanceKm(arrival.distanceMeters)}`, formatUpdatedAgo(updatedAt, now)].join(' · ');
}
