// Modelo del viaje en vivo: lo que la app muestra de un bus en camino.
// Sin React, HTTP ni mapas: solo datos.

export type Coordinate = { latitude: number; longitude: number };

/** Línea de la ruta: las 4 de RouteBadge. Da el color. */
export type RouteLine = 'N' | 'S' | 'V' | 'C';

/** Los 4 estados de una parada en el Figma. Los calcula getStopStates con la posición del bus. */
export type LiveStopState = 'done' | 'current' | 'next' | 'last';

export type LiveStop = {
  id: string;
  name: string;
  coordinate: Coordinate;
  state: LiveStopState;
  /** Hora en que pasó o en que se estima que llegue, por ejemplo "06:42". */
  time: string;
  /** La parada donde espera el estudiante. */
  isMine: boolean;
  /** Si lleva marcador en el mapa: el Figma dibuja 4 de las 5 paradas. */
  isOnMap: boolean;
};

export type LiveRoute = {
  line: RouteLine;
  /** Código de la ruta, por ejemplo "N1". */
  label: string;
  /** Hacia dónde va, por ejemplo "UCE". */
  destination: string;
  /** Trazado de la ruta, en orden. Puede tener puntos que no son paradas. */
  path: Coordinate[];
};

export type BusPosition = {
  coordinate: Coordinate;
  /** Rumbo en grados desde el norte, en sentido horario (heading en el backend, que puede no traerlo). */
  heading?: number;
};

/** Llegada del bus a la parada del estudiante. */
export type StopArrival = {
  stopName: string;
  etaMinutes: number;
  /** Hora de llegada, por ejemplo "06:42". */
  time: string;
  distanceMeters: number;
  /** Avance del bus hasta la parada, de 0 a 1. */
  progress: number;
};

export type LiveTrip = {
  tripId: string;
  busNumber: string;
  route: LiveRoute;
  stops: LiveStop[];
  bus: BusPosition;
  arrival: StopArrival;
  /** Ubicación del estudiante. Con datos reales vendrá del GPS del teléfono, no del backend. */
  userLocation: Coordinate;
  /** Momento de la última posición, en ms desde 1970 (recorded_at en el backend). */
  updatedAt: number;
};
