// Cálculos sobre el trazado de una ruta: distancias, posición, rumbo y avance.
// Lógica pura, sin React ni mapas, para poder probarla.
import type { Coordinate } from './liveTrip';

const EARTH_RADIUS_METERS = 6_371_000;

const toRadians = (degrees: number) => (degrees * Math.PI) / 180;
const clamp01 = (value: number) => Math.min(Math.max(value, 0), 1);

/** Distancia en línea recta entre dos puntos, en metros (haversine). */
export function getDistanceMeters(from: Coordinate, to: Coordinate): number {
  const halfLatitude = Math.sin(toRadians(to.latitude - from.latitude) / 2);
  const halfLongitude = Math.sin(toRadians(to.longitude - from.longitude) / 2);
  const h =
    halfLatitude ** 2 + Math.cos(toRadians(from.latitude)) * Math.cos(toRadians(to.latitude)) * halfLongitude ** 2;
  return 2 * EARTH_RADIUS_METERS * Math.asin(Math.sqrt(h));
}

/** Rumbo de un punto a otro, de 0 a 360 grados desde el norte y en sentido horario. */
export function getHeading(from: Coordinate, to: Coordinate): number {
  const fromLatitude = toRadians(from.latitude);
  const toLatitude = toRadians(to.latitude);
  const deltaLongitude = toRadians(to.longitude - from.longitude);
  const y = Math.sin(deltaLongitude) * Math.cos(toLatitude);
  const x =
    Math.cos(fromLatitude) * Math.sin(toLatitude) - Math.sin(fromLatitude) * Math.cos(toLatitude) * Math.cos(deltaLongitude);
  return ((Math.atan2(y, x) * 180) / Math.PI + 360) % 360;
}

/** Largo del trazado, en metros. */
export function getPathLength(path: Coordinate[]): number {
  return path.slice(1).reduce((total, point, index) => total + getDistanceMeters(path[index], point), 0);
}

/**
 * Punto a `meters` del inicio del trazado y rumbo del tramo donde cae.
 * Fuera del trazado se queda en su inicio o en su final. Con menos de 2 puntos no hay rumbo.
 */
export function getPositionAlongPath(path: Coordinate[], meters: number): { coordinate: Coordinate; heading?: number } {
  if (path.length === 0) throw new Error('El trazado de la ruta está vacío.');
  let remaining = Math.max(meters, 0);
  for (let index = 1; index < path.length; index++) {
    const from = path[index - 1];
    const to = path[index];
    const length = getDistanceMeters(from, to);
    if (remaining <= length || index === path.length - 1) {
      const ratio = length > 0 ? clamp01(remaining / length) : 0;
      return {
        coordinate: {
          latitude: from.latitude + (to.latitude - from.latitude) * ratio,
          longitude: from.longitude + (to.longitude - from.longitude) * ratio,
        },
        heading: getHeading(from, to),
      };
    }
    remaining -= length;
  }
  return { coordinate: path[0] };
}

/** Avance de 0 a 1. Sin distancia que recorrer, 1. */
export function getProgress(traveledMeters: number, totalMeters: number): number {
  return totalMeters > 0 ? clamp01(traveledMeters / totalMeters) : 1;
}

/**
 * Pone la posición del bus dentro del trazado, para dibujar aparte el tramo recorrido.
 * Va en el tramo más cercano al bus. doneCount: cuántos puntos se recorrieron, incluido el bus.
 */
export function insertBusInPath(path: Coordinate[], bus: Coordinate): { coordinates: Coordinate[]; doneCount: number } {
  if (path.length < 2) return { coordinates: path, doneCount: 0 };
  const distances = path.slice(1).map((point, index) => getDistanceToSegment(bus, path[index], point));
  const nearest = distances.indexOf(Math.min(...distances)) + 1;
  return { coordinates: [...path.slice(0, nearest), bus, ...path.slice(nearest)], doneCount: nearest + 1 };
}

/** Distancia de un punto al trazado, en metros. Sin puntos en el trazado, Infinity. */
export function getDistanceToPath(point: Coordinate, path: Coordinate[]): number {
  if (path.length === 1) return getDistanceMeters(point, path[0]);
  return Math.min(...path.slice(1).map((to, index) => getDistanceToSegment(point, path[index], to)));
}

// Distancia de un punto a un tramo, en metros.
function getDistanceToSegment(point: Coordinate, from: Coordinate, to: Coordinate): number {
  // A escala de ciudad la Tierra se trata como plana: un grado de longitud se acorta con la latitud.
  const longitudeScale = Math.cos(toRadians(point.latitude));
  const segmentX = (to.longitude - from.longitude) * longitudeScale;
  const segmentY = to.latitude - from.latitude;
  const pointX = (point.longitude - from.longitude) * longitudeScale;
  const pointY = point.latitude - from.latitude;
  const squaredLength = segmentX ** 2 + segmentY ** 2;
  const ratio = squaredLength > 0 ? clamp01((pointX * segmentX + pointY * segmentY) / squaredLength) : 0;
  return getDistanceMeters(point, {
    latitude: from.latitude + (to.latitude - from.latitude) * ratio,
    longitude: from.longitude + (to.longitude - from.longitude) * ratio,
  });
}
