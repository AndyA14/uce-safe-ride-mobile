// Buses de una ruta en sus dos sentidos. Lógica pura, sin React, para poder probarla.

/** Cuándo sale un bus: en unos minutos o a una hora fija ("17:30"). */
export type BusDeparture = { inMinutes: number } | { time: string };

export type BusSituation =
  /** En camino. `etaMinutes`: hasta la parada del estudiante. */
  | { kind: 'onRoute'; etaMinutes: number }
  /** Por salir de `from`, por ejemplo "Carcelén". */
  | { kind: 'departing'; from: string; departure: BusDeparture }
  /** Detenido en `place`, por ejemplo "la UCE". */
  | { kind: 'parked'; place: string }
  /** Solo programado: sale más tarde, a esa hora. */
  | { kind: 'scheduled'; departureTime: string };

export type RouteBus = {
  /** Número del bus, por ejemplo "12". No se repite en una misma lista. */
  busNumber: string;
  driverName: string;
  seatsTaken: number;
  seatsTotal: number;
  situation: BusSituation;
};

export type RouteBuses = {
  routeId: string;
  /** Por ejemplo "Ruta Norte". */
  routeName: string;
  /** El campus, por ejemplo "UCE". */
  campusName: string;
  toCampus: RouteBus[];
  fromCampus: RouteBus[];
};

export type BusDirection = 'toCampus' | 'fromCampus';

export function getFreeSeats({ seatsTaken, seatsTotal }: Pick<RouteBus, 'seatsTaken' | 'seatsTotal'>): number {
  return Math.max(seatsTotal - seatsTaken, 0);
}

export type BusStatus = 'onRoute' | 'departing' | 'full';

/** El estado que se destaca. Un bus programado, o detenido con asientos libres, no destaca ninguno. */
export function getBusStatus(bus: RouteBus): BusStatus | undefined {
  const { kind } = bus.situation;
  if (kind === 'onRoute' || kind === 'departing') return kind;
  return kind === 'parked' && getFreeSeats(bus) === 0 ? 'full' : undefined;
}

/** Qué abre un bus: el perfil de su conductor o, si solo está programado, el detalle de la ruta. */
export function getBusDestination({ situation }: Pick<RouteBus, 'situation'>): 'driver' | 'routeDetail' {
  return situation.kind === 'scheduled' ? 'routeDetail' : 'driver';
}
