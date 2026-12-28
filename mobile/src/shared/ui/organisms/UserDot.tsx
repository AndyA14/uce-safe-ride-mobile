// Organismo UserDot del Figma: la ubicación del usuario en el mapa, un punto con halo.
// Se usa dentro de MapView.
import { View } from 'react-native';
import type { LatLng } from 'react-native-maps';

import { useTheme } from '@shared/theme';

import { getShadowRoom } from './mapMath';
import { MapPoint } from './MapPoint';

export type UserDotProps = {
  coordinate: LatLng;
};

// Medidas del Figma.
const HALO_SIZE = 56;
const DOT_SIZE = 18;
const DOT_BORDER_WIDTH = 3;
// No está en el Figma: el usuario queda encima de las paradas y debajo del bus.
const Z_INDEX = 2;

export function UserDot({ coordinate }: UserDotProps) {
  const { mode, colors, elevation } = useTheme();

  return (
    <MapPoint
      coordinate={coordinate}
      appearanceKey={mode}
      shadowRoom={getShadowRoom(elevation.glowLive.boxShadow, (HALO_SIZE - DOT_SIZE) / 2)}
      zIndex={Z_INDEX}
    >
      {/* Halo: #2962FF al 18 % en claro (= status.info18). */}
      <View
        style={{
          width: HALO_SIZE,
          height: HALO_SIZE,
          borderRadius: HALO_SIZE / 2,
          backgroundColor: colors.status.info18,
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <View
          style={{
            width: DOT_SIZE,
            height: DOT_SIZE,
            borderRadius: DOT_SIZE / 2,
            borderWidth: DOT_BORDER_WIDTH,
            borderColor: colors.text.onBrand, // blanco en los dos modos
            backgroundColor: colors.status.info, // #2962FF en claro
            // Sombra del Figma: 0, 0, desenfoque 14 (= glowLive).
            ...elevation.glowLive,
          }}
        />
      </View>
    </MapPoint>
  );
}
