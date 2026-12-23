// Organismo NextStopBanner del Figma: aviso de la siguiente parada sobre un degradado de marca,
// con distancia, nombre de la parada, personas esperando y hora de llegada.
import { Text, View, type ViewStyle } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';

import { spacing, useTheme } from '@shared/theme';
import { Icon } from '@shared/ui/atoms';

import { getNextStopBannerLabel } from './organismLabels';

export type NextStopBannerProps = {
  stopName: string;
  /** Ya formateada, por ejemplo "350 m". */
  distance: string;
  waitingCount: number;
  /** Hora de llegada, por ejemplo "06:42". */
  arrivalTime: string;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const BANNER_GAP = 14; // no hay token para 14
const BANNER_PADDING = spacing.lg; // 16
// Mismo ángulo que el degradado de DriverCard (allí las constantes no están exportadas).
const GRADIENT_START = { x: 0.08, y: -0.06 };
const GRADIENT_END = { x: 0.68, y: 0.74 };
const ICON_BOX_SIZE = 60;
const ICON_BOX_RADIUS = 18; // no hay token para 18
const ICON_SIZE = 28;
const TEXTS_GAP = spacing['2xs']; // 2
const OVERLINE_OPACITY = 0.75;
const CAPTION_OPACITY = 0.85;
// Overline tiene interlineado 12 con letra 13: en Android recorta los trazos bajos (la "g").
// Se agranda el área del texto con padding y se devuelve con margen negativo: no cambia el diseño
// (mismo arreglo que StatTile).
const OVERLINE_CLIP_FIX = 4;

export function NextStopBanner(props: NextStopBannerProps) {
  const { stopName, distance, waitingCount, arrivalTime } = props;
  const { colors, typography, radius, elevation } = useTheme();

  const bannerStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    flexDirection: 'row',
    alignItems: 'center',
    gap: BANNER_GAP,
    padding: BANNER_PADDING,
    borderRadius: radius.xl, // 28
    // Sombra del Figma: 0, 12, desenfoque 48, #1F2687 al 22 % (= elevation3).
    ...elevation.elevation3,
  };

  return (
    <LinearGradient
      colors={[colors.brand.deep, colors.brand.primary]}
      start={GRADIENT_START}
      end={GRADIENT_END}
      style={bannerStyle}
      accessible
      accessibilityLabel={getNextStopBannerLabel(props)}
    >
      <View
        style={{
          width: ICON_BOX_SIZE,
          height: ICON_BOX_SIZE,
          borderRadius: ICON_BOX_RADIUS,
          backgroundColor: colors.status.warning,
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <Icon name="navigation-2" size={ICON_SIZE} color={colors.status.onWarning} />
      </View>

      {/* Ocupa el espacio que queda. */}
      <View style={{ flex: 1, gap: TEXTS_GAP }}>
        <Text
          style={[
            typography.overline,
            {
              color: colors.text.onBrand,
              opacity: OVERLINE_OPACITY,
              paddingBottom: OVERLINE_CLIP_FIX,
              marginBottom: -OVERLINE_CLIP_FIX,
            },
          ]}
        >
          Siguiente parada · {distance}
        </Text>
        <Text numberOfLines={1} style={[typography.displayLarge, { color: colors.text.onBrand }]}>
          {stopName}
        </Text>
        <Text style={[typography.caption, { color: colors.text.onBrand, opacity: CAPTION_OPACITY }]}>
          {waitingCount} esperando · llegada {arrivalTime}
        </Text>
      </View>
    </LinearGradient>
  );
}
