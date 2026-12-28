// Organismo BusMarker del Figma: el bus en el mapa, con un halo, el triángulo de rumbo y el ícono del bus.
// Se usa dentro de MapView.
import { StyleSheet, View } from 'react-native';
import type { LatLng } from 'react-native-maps';
import Svg, { Polygon } from 'react-native-svg';

import { useTheme } from '@shared/theme';
import { Icon } from '@shared/ui/atoms';

import { getShadowRoom, scaleShadow } from './mapMath';
import { MapPoint } from './MapPoint';

export type BusMarkerProps = {
  coordinate: LatLng;
  /** Rumbo en grados desde el norte, en sentido horario. Sin rumbo no se dibuja el triángulo. */
  heading?: number;
  /** Lado en px; escala todo el marcador. Por defecto 72; la flota del Figma usa 56. */
  size?: number;
};

// Medidas del Figma, para un marcador de 72.
const BASE_SIZE = 72;
const HEADING_WIDTH = 16;
const HEADING_HEIGHT = 12;
const HEADING_LEFT = 28;
const HEADING_TOP = 6;
const CORE_SIZE = 44;
const CORE_OFFSET = 14;
const CORE_BORDER_WIDTH = 3;
const ICON_SIZE = 22;
// No está en el Figma: el bus queda encima de las paradas y del usuario.
const Z_INDEX = 3;

export function BusMarker({ coordinate, heading, size = BASE_SIZE }: BusMarkerProps) {
  const { mode, colors, elevation } = useTheme();
  const scale = size / BASE_SIZE;
  // Sombra del Figma: 0, 12, desenfoque 32, #0033A0 al 35 % en los dos modos (= glowPrimary).
  const coreShadow = scaleShadow(elevation.glowPrimary.boxShadow, scale);

  return (
    <MapPoint
      coordinate={coordinate}
      appearanceKey={`${mode}-${size}-${heading}`}
      shadowRoom={getShadowRoom(coreShadow, CORE_OFFSET * scale)}
      zIndex={Z_INDEX}
    >
      <View style={{ width: size, height: size }}>
        {/* "pulse": #0033A0 al 18 % en claro (= brand.primary18). */}
        <View style={[StyleSheet.absoluteFill, { borderRadius: size / 2, backgroundColor: colors.brand.primary18 }]} />

        {/* La capa mide lo mismo que el marcador, así el triángulo gira alrededor del centro.
            Desviación: sin rumbo no hay triángulo, para no señalar una dirección falsa. */}
        {heading === undefined ? null : (
          <View style={[StyleSheet.absoluteFill, { transform: [{ rotate: `${heading}deg` }] }]}>
            <Svg
              width={HEADING_WIDTH * scale}
              height={HEADING_HEIGHT * scale}
              viewBox={`0 0 ${HEADING_WIDTH} ${HEADING_HEIGHT}`}
              style={{ position: 'absolute', left: HEADING_LEFT * scale, top: HEADING_TOP * scale }}
            >
              {/* Mismo color que el círculo "core" (brand.primary). */}
              <Polygon
                points={`${HEADING_WIDTH / 2},0 ${HEADING_WIDTH},${HEADING_HEIGHT} 0,${HEADING_HEIGHT}`}
                fill={colors.brand.primary}
              />
            </Svg>
          </View>
        )}

        <View
          style={{
            position: 'absolute',
            left: CORE_OFFSET * scale,
            top: CORE_OFFSET * scale,
            width: CORE_SIZE * scale,
            height: CORE_SIZE * scale,
            borderRadius: (CORE_SIZE * scale) / 2,
            borderWidth: CORE_BORDER_WIDTH * scale,
            borderColor: colors.text.onBrand, // blanco en los dos modos
            backgroundColor: colors.brand.primary, // #0033A0 en claro
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: coreShadow,
          }}
        >
          {/* Blanco en claro. En oscuro el círculo es amarillo y onPrimary pasa a oscuro para que se lea. */}
          <Icon name="bus-front" size={ICON_SIZE * scale} color={colors.brand.onPrimary} />
        </View>
      </View>
    </MapPoint>
  );
}
