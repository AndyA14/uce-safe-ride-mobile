// Datos de ejemplo del viaje en vivo: textos y cifras del Figma (Estudiante/Mapa en vivo y Mapa · paradas).
// Lógica pura: arma el viaje según los metros recorridos por el bus.
import type { Coordinate, LiveStop, LiveTrip } from '../domain/liveTrip';
import { getPathLength, getPositionAlongPath, getProgress } from '../domain/routeGeometry';
import { getStopStates } from '../domain/stopState';

// Coordenadas de backend/scripts/seed_demo.py (aproximadas, según ese archivo).
const CARCELEN: Coordinate = { latitude: -0.0943, longitude: -78.4729 };
const LA_OFELIA: Coordinate = { latitude: -0.1121, longitude: -78.4929 };
const LA_Y: Coordinate = { latitude: -0.1753, longitude: -78.4858 };
const UCE: Coordinate = { latitude: -0.2003, longitude: -78.5034 };
// Coordenada de EJEMPLO, no real: La Prensa es una parada del Figma que no está en seed_demo.
// Se puso entre La Ofelia y La Y, donde cuadran las cifras del Figma (a 1,8 km con el avance en 240/345).
const LA_PRENSA: Coordinate = { latitude: -0.13835, longitude: -78.48995 };
// Coordenada de EJEMPLO, no real: cerca de La Prensa, pero lo bastante lejos para que
// el punto del usuario no tape la parada al ver la ruta entera.
const USER_LOCATION: Coordinate = { latitude: -0.1423, longitude: -78.4999 };

// El trazado une las paradas en línea recta: no sigue las calles.
// Las 5 paradas y las horas del Figma (Estudiante/Mapa · paradas). Las horas son fijas.
// Los nombres NO corresponden al lugar real de su coordenada: "Av. América y Mañosca" usa la de La Ofelia
// y "Av. Universitaria" la de La Y, para conservar el trazado de ejemplo.
const STOPS = [
  { id: 'stop-1', name: 'Carcelén', coordinate: CARCELEN, time: '06:22', isMine: false, isOnMap: true },
  { id: 'stop-2', name: 'Av. América y Mañosca', coordinate: LA_OFELIA, time: '06:31', isMine: false, isOnMap: true },
  { id: 'stop-3', name: 'La Prensa', coordinate: LA_PRENSA, time: '06:42', isMine: true, isOnMap: true },
  // Sin marcador: el mapa del Figma solo dibuja 4 paradas.
  { id: 'stop-4', name: 'Av. Universitaria', coordinate: LA_Y, time: '06:49', isMine: false, isOnMap: false },
  { id: 'stop-5', name: 'UCE · Ciudadela', coordinate: UCE, time: '06:55', isMine: false, isOnMap: true },
];
const PATH = STOPS.map(({ coordinate }) => coordinate);
const STOP_METERS = PATH.map((_, index) => getPathLength(PATH.slice(0, index + 1)));
const MY_STOP_INDEX = STOPS.findIndex(({ isMine }) => isMine);
const MY_STOP = STOPS[MY_STOP_INDEX];

/** Metros del inicio de la ruta a la parada del estudiante. */
export const SAMPLE_MY_STOP_METERS = STOP_METERS[MY_STOP_INDEX];
/** Donde empieza el bus: a 1,8 km de la parada, como en el Figma. */
export const SAMPLE_START_METERS = SAMPLE_MY_STOP_METERS - 1800;
/** 1,8 km en 6 minutos, como en el Figma: 18 km/h. */
export const SAMPLE_METERS_PER_SECOND = 5;

/** El viaje de ejemplo con el bus a `traveledMeters` del inicio de la ruta. */
export function buildSampleLiveTrip(traveledMeters: number, updatedAt: number): LiveTrip {
  const states = getStopStates(STOP_METERS, traveledMeters);
  const distanceMeters = Math.max(SAMPLE_MY_STOP_METERS - traveledMeters, 0);
  // Se redondea a segundos antes de pasar a minutos, para que 360,0001 s no se cuente como 7 minutos.
  const etaSeconds = Math.round(distanceMeters / SAMPLE_METERS_PER_SECOND);

  return {
    tripId: 'sample-trip',
    busNumber: '12',
    route: { line: 'N', label: 'N1', destination: 'UCE', path: PATH },
    stops: STOPS.map((stop, index): LiveStop => ({ ...stop, state: states[index] })),
    bus: getPositionAlongPath(PATH, traveledMeters),
    arrival: {
      stopName: MY_STOP.name,
      etaMinutes: Math.ceil(etaSeconds / 60),
      time: MY_STOP.time,
      distanceMeters,
      progress: getProgress(traveledMeters, SAMPLE_MY_STOP_METERS),
    },
    userLocation: USER_LOCATION,
    updatedAt,
  };
}
