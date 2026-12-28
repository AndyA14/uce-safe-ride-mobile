// Relación entre la ruta y las zonas de riesgo.
// Lógica pura, sin React ni mapas, para poder probarla.
import type { Coordinate } from './liveTrip';
import type { RiskZone } from './riskZone';
import { getDistanceToPath } from './routeGeometry';

/** Metros entre la ruta y el borde de la zona. 0 si la ruta la toca o la cruza. */
export function getRouteDistanceToZone(path: Coordinate[], zone: Pick<RiskZone, 'center' | 'radiusMeters'>): number {
  return Math.max(getDistanceToPath(zone.center, path) - zone.radiusMeters, 0);
}

/** Si la ruta, entera y no solo lo que falta por recorrer, cruza alguna zona de nivel alto. */
export function routeCrossesHighRiskZone(path: Coordinate[], zones: RiskZone[]): boolean {
  return zones.some((zone) => zone.level === 'HIGH' && getRouteDistanceToZone(path, zone) === 0);
}
