// Fuente de ejemplo de las zonas de riesgo, sin red.
// Zonas INVENTADAS: ni el lugar, ni el radio, ni el nivel son datos reales de seguridad.
import type { RiskZoneSource } from '../application/RiskZoneSource';
import type { RiskZone } from '../domain/riskZone';

export const SAMPLE_RISK_ZONES: RiskZone[] = [
  // Cruza la ruta de ejemplo entre La Prensa y Av. Universitaria.
  {
    id: 'sample-high',
    name: 'Zona de ejemplo alta',
    center: { latitude: -0.158, longitude: -78.49 },
    radiusMeters: 900,
    level: 'HIGH',
  },
  // Cerca de la ruta, sin tocarla.
  {
    id: 'sample-medium',
    name: 'Zona de ejemplo media',
    center: { latitude: -0.125, longitude: -78.48 },
    radiusMeters: 700,
    level: 'MEDIUM',
  },
  {
    id: 'sample-low',
    name: 'Zona de ejemplo baja',
    center: { latitude: -0.19, longitude: -78.485 },
    radiusMeters: 500,
    level: 'LOW',
  },
];

export class SampleRiskZoneSource implements RiskZoneSource {
  async list(): Promise<RiskZone[]> {
    return SAMPLE_RISK_ZONES;
  }
}
