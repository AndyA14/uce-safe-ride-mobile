// Textos de Detalle de ruta. Lógica pura, sin React Native ni el tema, para poder probarla.
import type { LiveStop } from '../domain/liveTrip';
import type { RouteDetail } from '../domain/routeDetail';
import { formatStopDetail } from './liveTripFormat';

/** "Ruta Norte → UCE" */
export function formatRouteTitle({ routeName, trip }: Pick<RouteDetail, 'routeName' | 'trip'>): string {
  return `${routeName} → ${trip.route.destination}`;
}

/** Dato del encabezado: lo que se ve y lo que lee el lector de pantalla. */
export type RouteFact = { label: string; accessibilityLabel: string };

/** "25 min", "18/30" y "Bus 12 · PBX-1234" */
export function getRouteFacts(detail: RouteDetail): { duration: RouteFact; seats: RouteFact; bus: RouteFact } {
  const { durationMinutes, seatsTaken, seatsTotal, busPlate, trip } = detail;
  return {
    duration: { label: `${durationMinutes} min`, accessibilityLabel: `Dura ${durationMinutes} minutos` },
    seats: {
      label: `${seatsTaken}/${seatsTotal}`,
      accessibilityLabel: `${seatsTaken} de ${seatsTotal} asientos ocupados`,
    },
    bus: { label: `Bus ${trip.busNumber} · ${busPlate}`, accessibilityLabel: `Bus ${trip.busNumber}, placa ${busPlate}` },
  };
}

/** "Tu parada · en 6 min" en la parada actual. Las demás no llevan detalle, a diferencia del panel del mapa. */
export function formatRouteStopDetail(
  stop: Pick<LiveStop, 'state' | 'time' | 'isMine'>,
  myStopEtaMinutes: number,
): string | undefined {
  // Los minutos son hasta la parada del estudiante: si la actual es otra, no hay qué decir.
  return stop.state === 'current' && stop.isMine ? formatStopDetail(stop, myStopEtaMinutes) : undefined;
}

/** Para el lector de pantalla: "Recorrido: Carcelén, 06:22; La Prensa, Tu parada · en 6 min, 06:42" */
export function getStopsLabel(stops: Pick<LiveStop, 'name' | 'state' | 'time' | 'isMine'>[], myStopEtaMinutes: number): string {
  const rows = stops.map((stop) =>
    [stop.name, formatRouteStopDetail(stop, myStopEtaMinutes), stop.time].filter(Boolean).join(', '),
  );
  return `Recorrido: ${rows.join('; ')}`;
}

/** "Reservar asiento 14" */
export function formatReserveLabel(seat: number): string {
  return `Reservar asiento ${seat}`;
}

// Desviación: el Figma no define una ruta sin detalle. Textos propios.
export const NO_DETAIL_TEXTS = {
  title: 'Detalle no disponible',
  message: 'Todavía no tenemos el recorrido de esta ruta.',
};
