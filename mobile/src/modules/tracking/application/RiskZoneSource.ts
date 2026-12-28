// De dónde salen las zonas de riesgo. Hoy la implementa SampleRiskZoneSource (datos de ejemplo);
// después, un adaptador con GET /risk-zones.
// OJO: hoy el backend solo deja leer las zonas a admin, soporte y conductor. Con un estudiante responde 403:
// hay que acordar ese permiso antes de conectar esta pantalla.
import type { RiskZone } from '../domain/riskZone';

export interface RiskZoneSource {
  /** Las zonas activas. */
  list(): Promise<RiskZone[]>;
}
