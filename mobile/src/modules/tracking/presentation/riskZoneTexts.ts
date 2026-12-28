// Textos de la capa de zonas de riesgo (Figma, Estudiante/Mapa · zonas de riesgo).
import type { RiskLevel } from '../domain/riskZone';

export const RISK_ALERT_TITLE = 'Tu ruta cruza una zona de alta incidencia';
export const RISK_ALERT_DETAIL = 'Datos de robos por sector · guarda tu celular y espera dentro del bus';

/** Leyenda, en el orden del Figma. */
export const RISK_LEGEND: { level: RiskLevel; label: string }[] = [
  { level: 'HIGH', label: 'Alta' },
  { level: 'MEDIUM', label: 'Media' },
  { level: 'LOW', label: 'Baja' },
];

// No están en el Figma: lo que anuncia el lector de pantalla.
export const RISK_LEGEND_ACCESSIBILITY_LABEL = 'Zonas de riesgo: alta en rojo, media en naranja y baja en verde';
export const SHOW_ZONES_LABEL = 'Mostrar zonas de riesgo';
export const HIDE_ZONES_LABEL = 'Ocultar zonas de riesgo';
