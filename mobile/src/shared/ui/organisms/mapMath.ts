// Cálculos del mapa: vista inicial, tramos de la ruta, colores de las zonas de riesgo y sombras de los marcadores.
// Lógica pura: no importa el tema ni componentes, para poder probarla.
import type { BoxShadowValue } from 'react-native';
import type { LatLng, Region } from 'react-native-maps';

/** Mismos valores que RiskLevel en el backend: bajo, medio y alto. */
export type RiskLevel = 'LOW' | 'MEDIUM' | 'HIGH';

// No está en el Figma: aire alrededor de las coordenadas, para que los marcadores no queden en el borde.
const REGION_MARGIN_FACTOR = 1.4;
// No está en el Figma: lado mínimo de la vista, en grados (unos 1,1 km), para una sola coordenada.
const REGION_MIN_DELTA = 0.01;

/** Tamaño del mapa en pantalla. */
export type MapSize = { width: number; height: number };
/** Parte del mapa que tapan otros elementos. A los lados, por defecto 0. */
export type MapPadding = { top: number; bottom: number; left?: number; right?: number };

/**
 * Región del mapa entero en la que todas las coordenadas quedan, con aire, dentro de la parte sin tapar.
 * Sin coordenadas o sin tamaño, undefined.
 */
export function getRegionForCoordinates(
  coordinates: LatLng[],
  { width, height }: MapSize,
  { top, bottom, left = 0, right = 0 }: MapPadding = { top: 0, bottom: 0 },
): Region | undefined {
  if (coordinates.length === 0 || width <= 0 || height <= 0) return undefined;
  const latitudes = coordinates.map(({ latitude }) => latitude);
  const longitudes = coordinates.map(({ longitude }) => longitude);
  const [south, north] = [Math.min(...latitudes), Math.max(...latitudes)];
  const [west, east] = [Math.min(...longitudes), Math.max(...longitudes)];
  const freeHeight = Math.max(height - top - bottom, 1);
  const freeWidth = Math.max(width - left - right, 1);
  // Grados por píxel: la escala más alejada de las dos, para que quepa a lo alto y a lo ancho.
  // Se usa la misma en los dos ejes: vale cerca del ecuador, como en Quito.
  const scale = Math.max(
    Math.max((north - south) * REGION_MARGIN_FACTOR, REGION_MIN_DELTA) / freeHeight,
    Math.max((east - west) * REGION_MARGIN_FACTOR, REGION_MIN_DELTA) / freeWidth,
  );
  return {
    // Si abajo se tapa más que arriba, el centro del mapa baja (al sur) y las coordenadas se ven más arriba.
    latitude: (south + north) / 2 - (scale * (bottom - top)) / 2,
    // Lo mismo a los lados: si se tapa más a la izquierda, las coordenadas se ven más a la derecha.
    longitude: (west + east) / 2 + (scale * (right - left)) / 2,
    latitudeDelta: scale * height,
    longitudeDelta: scale * width,
  };
}

/**
 * Parte la ruta en el tramo recorrido (los primeros doneCount puntos) y el pendiente.
 * Los dos comparten el último punto recorrido, para que no quede un hueco.
 * Un tramo de menos de 2 puntos no es una línea: queda vacío.
 */
export function splitRoute(coordinates: LatLng[], doneCount: number): { done: LatLng[]; pending: LatLng[] } {
  const count = Math.min(Math.max(Math.trunc(doneCount) || 0, 0), coordinates.length);
  const asLine = (points: LatLng[]) => (points.length >= 2 ? points : []);
  return {
    done: asLine(coordinates.slice(0, count)),
    pending: asLine(coordinates.slice(Math.max(count - 1, 0))),
  };
}

// Colores de las zonas del Figma. Sin token: no coinciden con los de colors.status.
export const RISK_COLORS: Record<RiskLevel, string> = { HIGH: '#DB2626', MEDIUM: '#F59E0A', LOW: '#17A34A' };
const RISK_FILL_ALPHA = '3D'; // 24 %
const RISK_STROKE_ALPHA = 'B3'; // 70 %

/** Relleno al 24 % y borde al 70 % del color del nivel, en #RRGGBBAA. */
export function getRiskZoneColors(level: RiskLevel): { fill: string; stroke: string } {
  const color = RISK_COLORS[level];
  return { fill: `${color}${RISK_FILL_ALPHA}`, stroke: `${color}${RISK_STROKE_ALPHA}` };
}

/** Un valor de sombra en número; los tokens del tema siempre lo son. */
const toNumber = (value: number | string | undefined) => (typeof value === 'number' ? value : 0);

/** La sombra a otra escala, para los marcadores con tamaño variable. */
export function scaleShadow(shadows: BoxShadowValue[], scale: number): BoxShadowValue[] {
  return shadows.map((shadow) => ({
    ...shadow,
    offsetX: toNumber(shadow.offsetX) * scale,
    offsetY: toNumber(shadow.offsetY) * scale,
    blurRadius: toNumber(shadow.blurRadius) * scale,
    spreadDistance: toNumber(shadow.spreadDistance) * scale,
  }));
}

/**
 * Cuánto sobresale la sombra de la caja del marcador, si la figura que la lleva está a `inset` de su borde.
 * Es el espacio transparente que hay que dejar alrededor: Android dibuja el marcador en una imagen del
 * tamaño de su caja y cortaría lo que se salga. Es igual en los 4 lados para no mover el centro.
 */
export function getShadowRoom(shadows: BoxShadowValue[], inset = 0): number {
  const reach = shadows.map(
    ({ offsetX, offsetY, blurRadius, spreadDistance }) =>
      Math.max(Math.abs(toNumber(offsetX)), Math.abs(toNumber(offsetY))) + toNumber(blurRadius) + toNumber(spreadDistance),
  );
  return Math.ceil(Math.max(0, ...reach.map((value) => value - inset)));
}
