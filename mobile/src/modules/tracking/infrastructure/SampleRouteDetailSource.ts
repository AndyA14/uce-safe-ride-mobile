// Fuente de ejemplo del detalle de una ruta, sin red. Textos y cifras del Figma (Estudiante/Detalle de ruta).
// El viaje sale de la LiveTripSource que recibe, así se ve el mismo bus que en Inicio y en Mapa.
//
// Se cambia por un adaptador que una:
// - GET /routes/{id}: nombre, origen, destino, polyline y paradas (nombre y ubicación).
// - GET /trips/upcoming: capacity, occupied_seats, scheduled_departure, status y bus_status.
// - GET /tracking/trips/{id}/eta: los minutos hasta una parada. POST /trips/{id}/reservations: la reserva.
// Lo que el backend todavía no entrega:
// - El número del bus ("12"): VehicleOut solo trae la placa y el modelo.
// - La hora estimada y el estado de cada parada (hecha, actual o siguiente).
// - Los minutos que dura el viaje.
// - Qué asiento se ofrece para reservar.
// - Cuál es la parada del estudiante.
import type { LiveTripSource } from '../application/LiveTripSource';
import type { RouteDetailSource } from '../application/RouteDetailSource';
import type { RouteDetail } from '../domain/routeDetail';

// El Figma solo define el detalle de Ruta Norte. Es el mismo id que usan los datos de ejemplo de transit.
export const SAMPLE_DETAIL_ROUTE_ID = 'sample-ruta-norte';

const SAMPLE_DETAIL: Omit<RouteDetail, 'trip'> = {
  routeId: SAMPLE_DETAIL_ROUTE_ID,
  routeName: 'Ruta Norte',
  // Los dos estados del Figma: "En curso" en Detalle de ruta y "En ruta" en Perfil del conductor.
  tripStatus: 'inProgress',
  busStatus: 'onRoute',
  durationMinutes: 25,
  // La de "Todas activas": este frame no la muestra.
  departureTime: '06:30',
  seatsTaken: 18,
  seatsTotal: 30,
  busPlate: 'PBX-1234',
  seatToReserve: 14,
};

export class SampleRouteDetailSource implements RouteDetailSource {
  constructor(private readonly liveTripSource: LiveTripSource) {}

  watch(routeId: string, callback: (detail: RouteDetail | null) => void): () => void {
    if (routeId !== SAMPLE_DETAIL_ROUTE_ID) {
      callback(null);
      return () => {};
    }
    return this.liveTripSource.watch((trip) => callback({ ...SAMPLE_DETAIL, trip }));
  }
}
