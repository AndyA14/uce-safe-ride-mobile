// Fuente de ejemplo de las paradas de una ruta, sin red. Textos y horas del Figma (Estudiante/Paradas de la ruta).
// El viaje sale de la LiveTripSource que recibe: el mismo Bus 12 y la misma parada que en Mapa y Detalle de ruta.
//
// Se cambia por un adaptador que use GET /routes/{id}: nombre, polyline y paradas (nombre y orden).
// Lo que el backend todavía no entrega:
// - La hora y el estado de cada parada.
// - Los horarios de cada sentido.
// - Cuántos estudiantes esperan en una parada.
// - Cuál es la parada del estudiante.
import type { LiveTripSource } from '../application/LiveTripSource';
import type { RouteStopsSource } from '../application/RouteStopsSource';
import type { LiveTrip } from '../domain/liveTrip';
import { getPathLength } from '../domain/routeGeometry';
import { reverseDirection, type RouteStop, type RouteStops } from '../domain/routeStops';
import { getStopStates } from '../domain/stopState';
import { SAMPLE_MY_STOP_METERS } from './sampleLiveTrip';
import { SAMPLE_DETAIL_ROUTE_ID } from './SampleRouteDetailSource';

// El Figma muestra aquí 8 paradas, y 5 en Mapa y en Detalle. `position`: lugar en el trazado de ejemplo, que tiene un
// punto por cada una de esas 5 (de 0 a 4). Las tres que faltan van a mitad de su tramo: no es su lugar real.
const STOPS = [
  { id: 'route-stop-1', position: 0, name: 'Carcelén (terminal)', time: '06:22', isMine: false },
  { id: 'route-stop-2', position: 0.5, name: 'Av. Diego de Vásquez', time: '06:26', isMine: false },
  { id: 'route-stop-3', position: 1, name: 'Av. América y Mañosca', time: '06:31', isMine: false },
  { id: 'route-stop-4', position: 2, name: 'La Prensa', time: '06:42', isMine: true, waitingCount: 4 },
  { id: 'route-stop-5', position: 2.5, name: 'El Labrador', time: '06:45', isMine: false },
  { id: 'route-stop-6', position: 3, name: 'Av. Universitaria', time: '06:49', isMine: false },
  { id: 'route-stop-7', position: 3.5, name: 'Facultad de Ingeniería', time: '06:53', isMine: false },
  { id: 'route-stop-8', position: 4, name: 'UCE · Ciudadela', time: '06:55', isMine: false },
];
// Las del Figma. OJO: allí la salida es 06:30, pero la primera parada marca 06:22. Se muestran tal cual.
const TO_CAMPUS_DEPARTURE = '06:30';
/** También en Buses de la ruta. */
export const FROM_CAMPUS_DEPARTURE = '17:30';

/** Las paradas de ejemplo, con sus estados según la posición del bus en `trip`. */
export function buildSampleRouteStops(trip: LiveTrip): RouteStops {
  const { path } = trip.route;
  const getMeters = (position: number) => {
    const index = Math.floor(position);
    const from = getPathLength(path.slice(0, index + 1));
    const to = getPathLength(path.slice(0, index + 2));
    return from + (to - from) * (position - index);
  };
  const states = getStopStates(
    STOPS.map(({ position }) => getMeters(position)),
    SAMPLE_MY_STOP_METERS - trip.arrival.distanceMeters,
  );
  const stops = STOPS.map(
    ({ id, name, time, isMine, waitingCount }, index): RouteStop => ({
      id,
      name,
      time,
      isMine,
      waitingCount,
      state: states[index],
    }),
  );
  return {
    routeId: SAMPLE_DETAIL_ROUTE_ID,
    routeName: 'Ruta Norte',
    isFavorite: true,
    trip,
    toCampus: { departureTime: TO_CAMPUS_DEPARTURE, stops },
    // Desviación: el Figma solo dibuja el sentido "Hacia". Las horas de "Desde" son de EJEMPLO, calculadas con los
    // intervalos de la mañana, hasta que el backend entregue los horarios de cada sentido.
    fromCampus: reverseDirection(stops, FROM_CAMPUS_DEPARTURE),
  };
}

export class SampleRouteStopsSource implements RouteStopsSource {
  constructor(private readonly liveTripSource: LiveTripSource) {}

  watch(routeId: string, callback: (routeStops: RouteStops | null) => void): () => void {
    if (routeId !== SAMPLE_DETAIL_ROUTE_ID) {
      callback(null);
      return () => {};
    }
    return this.liveTripSource.watch((trip) => callback(buildSampleRouteStops(trip)));
  }
}
