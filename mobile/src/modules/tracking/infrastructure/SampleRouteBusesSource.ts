// Fuente de ejemplo de los buses de una ruta, sin red. Textos y cifras del Figma (Estudiante/Buses de la ruta).
// El Bus 12 sale de la RouteDetailSource que recibe: el mismo viaje, asientos y minutos que en Detalle de ruta.
//
// Se cambia por un adaptador que use GET /trips/upcoming?route_id=: status, bus_status, scheduled_departure, capacity,
// occupied_seats y available_seats de cada viaje. GET /trips es solo para el personal: a un estudiante le responde 403.
// Lo que el backend todavía no entrega a un estudiante:
// - El número del bus: TripOut solo trae vehicle_id, y VehicleOut la placa.
// - El nombre del conductor: TripOut solo trae driver_id, y DriverOut no se debe usar (cédula, teléfono, licencia).
// - Los minutos hasta su parada en una lista: GET /tracking/trips/{id}/eta?stop_id= es de un viaje a la vez.
// - Si el viaje es de ida o de vuelta.
import type { RouteBusesSource } from '../application/RouteBusesSource';
import type { RouteDetailSource } from '../application/RouteDetailSource';
import type { RouteBus, RouteBuses } from '../domain/routeBuses';
import type { RouteDetail } from '../domain/routeDetail';
import { SAMPLE_DRIVER_NAME } from './SampleDriverProfileSource';
import { FROM_CAMPUS_DEPARTURE } from './SampleRouteStopsSource';

const SEATS_TOTAL = 30;
const OTHER_BUSES: RouteBus[] = [
  {
    busNumber: '4',
    driverName: 'Joseph Ponce',
    seatsTaken: 0,
    seatsTotal: SEATS_TOTAL,
    situation: { kind: 'departing', from: 'Carcelén', departure: { inMinutes: 12 } },
  },
  {
    busNumber: '9',
    driverName: 'Petter Rodríguez',
    seatsTaken: SEATS_TOTAL,
    seatsTotal: SEATS_TOTAL,
    situation: { kind: 'parked', place: 'la UCE' },
  },
  {
    busNumber: '15',
    driverName: 'Diego Tipán',
    seatsTaken: 0,
    seatsTotal: SEATS_TOTAL,
    situation: { kind: 'scheduled', departureTime: '07:10' },
  },
];

/** Los buses de ejemplo, con el Bus 12 según `detail`. */
export function buildSampleRouteBuses({ routeId, routeName, trip, seatsTaken, seatsTotal }: RouteDetail): RouteBuses {
  const liveBus = { busNumber: trip.busNumber, driverName: SAMPLE_DRIVER_NAME, seatsTotal };
  const campusName = trip.route.destination;
  return {
    routeId,
    routeName,
    campusName,
    toCampus: [
      { ...liveBus, seatsTaken, situation: { kind: 'onRoute', etaMinutes: trip.arrival.etaMinutes } },
      ...OTHER_BUSES,
    ],
    // Desviación: el Figma no dibuja la lista de "Vuelta". Dato de EJEMPLO: solo el Bus 12, vacío y con la misma salida
    // que en Paradas de la ruta.
    fromCampus: [
      {
        ...liveBus,
        seatsTaken: 0,
        situation: { kind: 'departing', from: `la ${campusName}`, departure: { time: FROM_CAMPUS_DEPARTURE } },
      },
    ],
  };
}

export class SampleRouteBusesSource implements RouteBusesSource {
  constructor(private readonly routeDetailSource: RouteDetailSource) {}

  watch(routeId: string, callback: (routeBuses: RouteBuses | null) => void): () => void {
    // Solo Ruta Norte tiene detalle, y por eso buses.
    return this.routeDetailSource.watch(routeId, (detail) => callback(detail && buildSampleRouteBuses(detail)));
  }
}
