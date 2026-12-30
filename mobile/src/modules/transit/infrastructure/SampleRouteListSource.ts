// Fuente de ejemplo de las rutas en servicio, sin red. Textos y cifras del Figma (Estudiante/Rutas · Todas activas).
//
// Se cambia por un adaptador que una GET /routes (RouteOut: id, name, origin, destination) con GET /trips/upcoming
// (TripOut: scheduled_departure, capacity, occupied_seats, available_seats) por route_id.
// Lo que el backend todavía no entrega:
// - El código de línea ("N1") y la línea que da el color.
// - La foto de la ruta.
// - El número del bus ("12"): TripOut trae vehicle_id, y VehicleOut solo la placa.
// - El estado "A tiempo": bus_status dice, por ejemplo, ON_ROUTE o FULL, no si va puntual.
// - Si el bus es accesible: VehicleOut no lo dice. Aquí es INVENTADO.
// - Qué facultades quedan cerca de una parada. Aquí es INVENTADO.
// - El sentido: solo se deduce de origen y destino.
// Los minutos sí existen, pero por viaje y hacia una parada: GET /tracking/trips/{id}/eta.
import type { RouteListSource } from '../application/RouteListSource';
import type { RouteSummary } from '../domain/routeSummary';

export const SAMPLE_ROUTES: RouteSummary[] = [
  {
    id: 'sample-ruta-norte',
    line: 'N',
    lineCode: 'N1',
    name: 'Ruta Norte',
    origin: 'Carcelén',
    destination: 'UCE · Ciudadela',
    status: 'on-time',
    etaMinutes: 6,
    departureTime: '06:30',
    seatsTaken: 18,
    seatsTotal: 30,
    busNumber: '12',
    direction: 'to-campus',
    isAccessible: true,
    faculties: ['Facultad de Ingeniería'],
  },
  {
    id: 'sample-ruta-sur',
    line: 'S',
    lineCode: 'S1',
    name: 'Ruta Sur',
    origin: 'Quitumbe',
    destination: 'UCE · Ciudadela',
    status: 'on-time',
    etaMinutes: 14,
    departureTime: '06:15',
    seatsTaken: 7,
    seatsTotal: 30,
    busNumber: '7',
    direction: 'to-campus',
    isAccessible: true,
    faculties: ['Facultad de Ingeniería'],
  },
];

export class SampleRouteListSource implements RouteListSource {
  async listInService(): Promise<RouteSummary[]> {
    return SAMPLE_ROUTES;
  }
}
