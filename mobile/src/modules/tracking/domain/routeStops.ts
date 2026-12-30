// Paradas de una ruta en sus dos sentidos. Lógica pura, sin React ni mapas, para poder probarla.
import type { Coordinate, LiveStop, LiveStopState, LiveTrip } from './liveTrip';

export type RouteStop = {
  id: string;
  name: string;
  state: LiveStopState;
  /** Hora en que pasa el bus, "06:42". */
  time: string;
  /** La parada donde espera el estudiante. */
  isMine: boolean;
  /** Cuántos estudiantes esperan ahí, si se sabe. */
  waitingCount?: number;
};

export type RouteDirection = {
  /** Hora local de salida, "06:30". */
  departureTime: string;
  /** En el orden del recorrido. */
  stops: RouteStop[];
};

export type RouteStops = {
  routeId: string;
  /** Por ejemplo "Ruta Norte". */
  routeName: string;
  isFavorite: boolean;
  /** El bus en curso, que va hacia el campus. */
  trip: LiveTrip;
  toCampus: RouteDirection;
  fromCampus: RouteDirection;
};

const MINUTES_PER_DAY = 24 * 60;

function toMinutes(time: string): number {
  const [hours, minutes] = time.split(':').map(Number);
  return hours * 60 + minutes;
}

function toTime(totalMinutes: number): string {
  const minutes = ((totalMinutes % MINUTES_PER_DAY) + MINUTES_PER_DAY) % MINUTES_PER_DAY;
  return `${String(Math.floor(minutes / 60)).padStart(2, '0')}:${String(minutes % 60).padStart(2, '0')}`;
}

/**
 * El sentido contrario: las paradas al revés, desde `departureTime` y con los mismos minutos entre una y otra.
 * No hay bus en curso: ninguna parada está hecha ni es la actual, y no se sabe cuántos esperan.
 */
export function reverseDirection(stops: RouteStop[], departureTime: string): RouteDirection {
  const departure = toMinutes(departureTime);
  const lastTime = stops.length > 0 ? toMinutes(stops[stops.length - 1].time) : 0;
  return {
    departureTime,
    stops: [...stops].reverse().map(({ id, name, time, isMine }, index) => ({
      id,
      name,
      isMine,
      state: index === stops.length - 1 ? 'last' : 'next',
      time: toTime(departure + lastTime - toMinutes(time)),
    })),
  };
}

/**
 * Tramo por donde el bus se acerca al estudiante: de la última parada hecha antes de la suya hasta la suya.
 * Solo cambia al pasar una parada, no con cada posición del bus. Sin parada del estudiante, todas.
 */
export function getApproachCoordinates(stops: Pick<LiveStop, 'coordinate' | 'state' | 'isMine'>[]): Coordinate[] {
  const mine = stops.findIndex(({ isMine }) => isMine);
  const doneBefore = stops.slice(0, Math.max(mine, 0)).filter(({ state }) => state === 'done').length;
  const section = mine === -1 ? stops : stops.slice(Math.max(doneBefore - 1, 0), mine + 1);
  return section.map(({ coordinate }) => coordinate);
}
