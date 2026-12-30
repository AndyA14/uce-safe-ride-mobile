// Detalle de una ruta: su viaje en vivo y los datos del encabezado.
// En el backend sale de varios sitios; lo que falta está anotado en SampleRouteDetailSource.
import type { LiveTrip } from './liveTrip';
import type { BusStatus, TripStatus } from './tripStatus';

export type RouteDetail = {
  routeId: string;
  /** Por ejemplo "Ruta Norte". */
  routeName: string;
  trip: LiveTrip;
  tripStatus: TripStatus;
  /** null si el conductor todavía no marcó ninguno. */
  busStatus: BusStatus | null;
  /** Lo que dura el viaje completo. */
  durationMinutes: number;
  /** Hora local de salida, "06:30". */
  departureTime: string;
  seatsTaken: number;
  seatsTotal: number;
  busPlate: string;
  /** Número del asiento que se ofrece reservar. */
  seatToReserve: number;
};
