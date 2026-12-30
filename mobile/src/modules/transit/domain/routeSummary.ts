// Ruta en servicio, con lo que muestra la tarjeta de la lista: la ruta y su próximo viaje.
// En el backend sale de varios sitios; lo que falta está anotado en SampleRouteListSource.

/** Línea de la ruta, que da su color: Norte, Sur, Valles o Centro. */
export type RouteLine = 'N' | 'S' | 'V' | 'C';

/** Estado del viaje. El Figma de esta pantalla solo muestra "A tiempo". */
export type RouteStatus = 'on-time';

/** Ida: hacia la UCE. Vuelta: desde la UCE. */
export type RouteDirection = 'to-campus' | 'from-campus';

export type RouteSummary = {
  id: string;
  line: RouteLine;
  /** Código que se muestra, por ejemplo "N1". */
  lineCode: string;
  name: string;
  origin: string;
  destination: string;
  status: RouteStatus;
  etaMinutes: number;
  /** Hora local de salida, "06:30". */
  departureTime: string;
  seatsTaken: number;
  seatsTotal: number;
  busNumber: string;
  // Solo para filtrar; la tarjeta no los muestra.
  direction: RouteDirection;
  /** El bus tiene rampa y asientos preferentes. */
  isAccessible: boolean;
  /** Facultades a las que sirve su parada en la UCE. */
  faculties: string[];
};
