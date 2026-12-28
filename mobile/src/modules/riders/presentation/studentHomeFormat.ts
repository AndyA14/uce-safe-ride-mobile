// Textos de la pantalla de inicio. Lógica pura, sin React Native ni el tema, para poder probarla.
import type { NearbyStop } from '@modules/transit';

import { getGreeting } from '../domain/greeting';
import type { HomeDeparture } from '../domain/studentHome';

/** "Buenos días, Andrés". Sin nombre, solo el saludo. */
export function formatGreeting(hour: number, firstName: string): string {
  const name = firstName.trim();
  return name ? `${getGreeting(hour)}, ${name}` : getGreeting(hour);
}

/** "Sal de casa a las 06:20 · caminas 4 min" */
export function formatDeparture({ leaveAt, walkMinutes }: HomeDeparture): string {
  return `Sal de casa a las ${leaveAt} · caminas ${walkMinutes} min`;
}

/** "4 min a pie", o "Tu destino" en la parada adonde va el estudiante. */
export function formatStopDetail(stop: Pick<NearbyStop, 'id' | 'walkMinutes'>, destinationStopId?: string): string {
  return stop.id === destinationStopId ? 'Tu destino' : `${stop.walkMinutes} min a pie`;
}

/** Etiqueta de la campana: el punto rojo solo se ve, así que se dice aquí. */
export function getNotificationsLabel(hasNew: boolean): string {
  return hasNew ? 'Notificaciones, hay nuevas' : 'Notificaciones';
}
