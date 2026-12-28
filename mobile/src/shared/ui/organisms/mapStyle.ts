// Estilo del mapa (customMapStyle de Google Maps) armado con los colores del tema (colors.map).
// Lógica pura: recibe los colores como argumento y no importa el tema ni componentes, para poder probarla.
import type { MapStyleElement } from 'react-native-maps';

/** Los colores de colors.map que usa el fondo del mapa. El de la ruta (route) lo usa MapView. */
export type MapStyleColors = {
  land: string;
  road: string;
  roadMajor: string;
  water: string;
  park: string;
  school: string;
  block: string;
  label: string;
};

const HIDDEN = [{ visibility: 'off' }];

/**
 * Reglas en orden: si dos afectan a lo mismo, gana la última.
 * Google no tiene una categoría "manzana": block se aplica a landscape.man_made (lo construido).
 * El Figma no dice qué vías son mayores: roadMajor se aplica a autopistas y avenidas (highway y arterial).
 */
export function buildMapStyle(colors: MapStyleColors): MapStyleElement[] {
  return [
    { elementType: 'geometry', stylers: [{ color: colors.land }] },
    { elementType: 'labels.icon', stylers: HIDDEN },
    { elementType: 'labels.text.fill', stylers: [{ color: colors.label }] },
    // El Figma no define el contorno de las etiquetas: se usa el color del suelo para que no se note.
    { elementType: 'labels.text.stroke', stylers: [{ color: colors.land }] },
    { featureType: 'landscape.man_made', elementType: 'geometry', stylers: [{ color: colors.block }] },
    // Sin puntos de interés: solo se ve la superficie de parques y centros educativos, sin sus etiquetas.
    { featureType: 'poi', stylers: HIDDEN },
    { featureType: 'poi.park', elementType: 'geometry', stylers: [{ visibility: 'on' }, { color: colors.park }] },
    { featureType: 'poi.school', elementType: 'geometry', stylers: [{ visibility: 'on' }, { color: colors.school }] },
    { featureType: 'road', elementType: 'geometry', stylers: [{ color: colors.road }] },
    { featureType: 'road.arterial', elementType: 'geometry', stylers: [{ color: colors.roadMajor }] },
    { featureType: 'road.highway', elementType: 'geometry', stylers: [{ color: colors.roadMajor }] },
    { featureType: 'transit', stylers: HIDDEN },
    { featureType: 'water', elementType: 'geometry', stylers: [{ color: colors.water }] },
  ];
}
