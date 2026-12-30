// Insignia (texto y tono) de cada estado del viaje y del bus. Lógica pura, sin React Native ni el tema, para poder
// probarla.
import type { BadgeTone } from '@shared/ui/atoms';

import type { RouteDetail } from '../domain/routeDetail';
import type { BusStatus, TripStatus } from '../domain/tripStatus';

export type StatusBadge = { label: string; tone: BadgeTone };

const TRIP_STATUS_BADGES: Record<TripStatus, StatusBadge> = {
  inProgress: { label: 'En curso', tone: 'success' },
  // Desviación: Detalle de ruta solo muestra "En curso" en el Figma. Los demás textos y tonos son propios.
  scheduled: { label: 'Programado', tone: 'info' },
  completed: { label: 'Finalizado', tone: 'neutral' },
  cancelled: { label: 'Cancelado', tone: 'danger' },
};

const BUS_STATUS_BADGES: Record<BusStatus, StatusBadge> = {
  onRoute: { label: 'En ruta', tone: 'success' },
  departing: { label: 'Por salir', tone: 'info' },
  full: { label: 'Lleno', tone: 'warning' },
  // Desviación: estos dos no salen en las pantallas de la ruta en el Figma. Los textos son los del backend; el tono, propio.
  almostFull: { label: 'Casi lleno', tone: 'warning' },
  atCampus: { label: 'En la UCE', tone: 'info' },
};

export function getTripStatusBadge(status: TripStatus): StatusBadge {
  return TRIP_STATUS_BADGES[status];
}

export function getBusStatusBadge(status: BusStatus): StatusBadge {
  return BUS_STATUS_BADGES[status];
}

/** El estado del bus o, si el conductor todavía no marcó ninguno, el del viaje. */
export function getCurrentBusBadge({ busStatus, tripStatus }: Pick<RouteDetail, 'busStatus' | 'tripStatus'>): StatusBadge {
  return busStatus ? getBusStatusBadge(busStatus) : getTripStatusBadge(tripStatus);
}
