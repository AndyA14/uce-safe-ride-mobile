// Datos de ejemplo del viaje en vivo: textos y cifras del Figma (Estudiante/Mapa en vivo).
// Lógica pura: arma el viaje según los metros recorridos por el bus.
import type { Coordinate, LiveStop, LiveTrip } from '../domain/liveTrip';
import { getPathLength, getPositionAlongPath, getProgress } from '../domain/routeGeometry';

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

// El trazado une los puntos en línea recta: no sigue las calles.
const PATH_TO_MY_STOP = [CARCELEN, LA_OFELIA, LA_PRENSA];
const PATH = [...PATH_TO_MY_STOP, LA_Y, UCE];

// El Figma muestra 4 paradas. La Y queda como punto del trazado, sin marcador, para no pasar de 4.
const STOPS = [
  { id: 'carcelen', name: 'Terminal Carcelén', coordinate: CARCELEN, meters: 0, isMine: false },
  { id: 'la-ofelia', name: 'La Ofelia', coordinate: LA_OFELIA, meters: getPathLength([CARCELEN, LA_OFELIA]), isMine: false },
  { id: 'la-prensa', name: 'La Prensa', coordinate: LA_PRENSA, meters: getPathLength(PATH_TO_MY_STOP), isMine: true },
  { id: 'uce', name: 'UCE Ciudad Universitaria', coordinate: UCE, meters: getPathLength(PATH), isMine: false },
];

/** Metros del inicio de la ruta a la parada del estudiante. */
export const SAMPLE_MY_STOP_METERS = getPathLength(PATH_TO_MY_STOP);
/** Donde empieza el bus: a 1,8 km de la parada, como en el Figma. */
export const SAMPLE_START_METERS = SAMPLE_MY_STOP_METERS - 1800;
/** 1,8 km en 6 minutos, como en el Figma: 18 km/h. */
export const SAMPLE_METERS_PER_SECOND = 5;

/** El viaje de ejemplo con el bus a `traveledMeters` del inicio de la ruta. */
export function buildSampleLiveTrip(traveledMeters: number, updatedAt: number): LiveTrip {
  const distanceMeters = Math.max(SAMPLE_MY_STOP_METERS - traveledMeters, 0);
  // Se redondea a segundos antes de pasar a minutos, para que 360,0001 s no se cuente como 7 minutos.
  const etaSeconds = Math.round(distanceMeters / SAMPLE_METERS_PER_SECOND);

  return {
    tripId: 'sample-trip',
    busNumber: '12',
    route: { line: 'N', label: 'N1', destination: 'UCE', path: PATH },
    stops: STOPS.map(
      ({ meters, ...stop }): LiveStop => ({ ...stop, state: traveledMeters >= meters ? 'done' : 'pending' }),
    ),
    bus: getPositionAlongPath(PATH, traveledMeters),
    arrival: {
      stopName: 'La Prensa',
      etaMinutes: Math.ceil(etaSeconds / 60),
      time: '06:42', // fija, la del Figma: no sale del reloj del teléfono
      distanceMeters,
      progress: getProgress(traveledMeters, SAMPLE_MY_STOP_METERS),
    },
    userLocation: USER_LOCATION,
    updatedAt,
  };
}
