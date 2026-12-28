// Organismo StopMarker del Figma: una parada en el mapa. "mine" es la parada del usuario.
// Se usa dentro de MapView.
import { View, type ViewStyle } from 'react-native';
import type { LatLng } from 'react-native-maps';

import { useTheme } from '@shared/theme';

import { getShadowRoom } from './mapMath';
import { MapPoint } from './MapPoint';

export type StopMarkerType = 'default' | 'mine';

export type StopMarkerProps = {
  coordinate: LatLng;
  /** Por defecto 'default'. */
  type?: StopMarkerType;
};

// Medidas del Figma.
const DEFAULT_SIZE = 18;
const MINE_SIZE = 28;
const BORDER_WIDTH = 4;
// No está en el Figma: las paradas quedan debajo del usuario y del bus.
const Z_INDEX = 1;

export function StopMarker({ coordinate, type = 'default' }: StopMarkerProps) {
  const { mode, colors, elevation } = useTheme();
  const isMine = type === 'mine';
  const size = isMine ? MINE_SIZE : DEFAULT_SIZE;

  const dotStyle: ViewStyle = {
    width: size,
    height: size,
    borderRadius: size / 2,
    borderWidth: BORDER_WIDTH,
    borderColor: isMine ? colors.text.onBrand : colors.map.route, // onBrand: blanco en los dos modos
    backgroundColor: isMine ? colors.status.warning : colors.bg.surface,
    // Sombra del Figma: 0, 8, desenfoque 32, #FFC107 al 45 % (= glowAccent).
    ...(isMine && elevation.glowAccent),
  };

  return (
    <MapPoint
      coordinate={coordinate}
      appearanceKey={`${mode}-${type}`}
      shadowRoom={isMine ? getShadowRoom(elevation.glowAccent.boxShadow) : 0}
      zIndex={Z_INDEX}
    >
      <View style={dotStyle} />
    </MapPoint>
  );
}
