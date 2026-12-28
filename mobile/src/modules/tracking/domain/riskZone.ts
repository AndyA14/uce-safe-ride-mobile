// Zona de riesgo: un círculo del mapa con un nivel. Mismos datos que GET /risk-zones del backend
// (contexto monitoring), que solo devuelve las zonas activas.
import type { Coordinate } from './liveTrip';

/** Mismos valores que RiskLevel en el backend: bajo, medio y alto. */
export type RiskLevel = 'LOW' | 'MEDIUM' | 'HIGH';

export type RiskZone = {
  id: string;
  name: string;
  description?: string;
  center: Coordinate;
  /** radius_m en el backend: de 50 a 5000. */
  radiusMeters: number;
  level: RiskLevel;
};
