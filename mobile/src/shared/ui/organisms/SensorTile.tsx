// Organismo SensorTile del Figma: tarjeta de un sensor del bus (por ejemplo la velocidad) para una cuadrícula
// de 2 columnas, con valor, etiqueta, mini-gráfica y estado (en línea, alerta o sin señal).
import { useState } from 'react';
import { Text, View, type LayoutChangeEvent, type ViewStyle } from 'react-native';
import Svg, { Polyline } from 'react-native-svg';

import { spacing, useTheme, type ColorTokens } from '@shared/theme';
import { Badge, Icon, type BadgeTone, type IconName } from '@shared/ui/atoms';

import { getSparklinePoints, toPolylinePoints } from './chartMath';
import { getSensorTileLabel } from './organismLabels';

export type SensorTileState = 'online' | 'alerta' | 'offline';

export type SensorTileProps = {
  state: SensorTileState;
  /** Por ejemplo "18 km/h". En offline se muestra "—", sin importar este valor. */
  value: string;
  /** Por ejemplo "Velocidad · Bus 12". */
  label: string;
  /** Serie de la mini-gráfica. */
  trend: number[];
  /** Por defecto 'gauge'. */
  icon?: IconName;
  /** Por defecto "En línea", "Alerta" o "Sin señal" según el estado. */
  statusLabel?: string;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const TILE_PADDING = 14; // no hay token para 14
const TILE_GAP = 10; // no hay token para 10
const TILE_BORDER_WIDTH = 1;
const TOP_ROW_GAP = spacing.sm; // 8
const ICON_BOX_SIZE = 34;
const ICON_BOX_RADIUS = 10; // no hay token para 10
const ICON_SIZE = 18;
const STATUS_DOT_SIZE = 10;
// Mini-gráfica: 28 de alto; la línea va en una banda de 18 que empieza a 4 del borde de arriba (y = 4..22).
const SPARKLINE_HEIGHT = 28;
const SPARKLINE_BAND_HEIGHT = 18;
const SPARKLINE_TOP = 4;
const SPARKLINE_STROKE_WIDTH = 2.5;
const OFFLINE_SPARKLINE_OPACITY = 0.3;
// El Figma define "—" como valor en offline.
const OFFLINE_VALUE = '—';

const DEFAULT_STATUS_LABELS: Record<SensorTileState, string> = {
  online: 'En línea',
  alerta: 'Alerta',
  offline: 'Sin señal',
};

const STATE_TONES: Record<SensorTileState, BadgeTone> = {
  online: 'success',
  alerta: 'warning',
  offline: 'danger',
};

// Color de tono de cada estado: punto y mini-gráfica.
function getToneColor(state: SensorTileState, colors: ColorTokens): string {
  switch (state) {
    case 'online':
      return colors.status.success;
    case 'alerta':
      return colors.status.warning;
    case 'offline':
      return colors.status.danger;
  }
}

export function SensorTile({ state, value, label, trend, icon = 'gauge', statusLabel }: SensorTileProps) {
  const { colors, typography, radius, elevation } = useTheme();
  // El ancho de la mini-gráfica es el del contenido de la tarjeta: se mide al dibujarla.
  const [sparklineWidth, setSparklineWidth] = useState(0);

  const toneColor = getToneColor(state, colors);
  const displayValue = state === 'offline' ? OFFLINE_VALUE : value;
  const shownStatusLabel = statusLabel ?? DEFAULT_STATUS_LABELS[state];

  const tileStyle: ViewStyle = {
    // Pensada para una fila de 2 columnas: las dos tarjetas se reparten el ancho por igual.
    flex: 1,
    gap: TILE_GAP,
    padding: TILE_PADDING,
    borderRadius: radius.xl, // 28
    borderWidth: TILE_BORDER_WIDTH,
    borderColor: colors.border.divider,
    backgroundColor: colors.bg.surface,
    // Sombra del Figma: 0, 1, desenfoque 2, #0F172A al 6 % (= elevation1).
    ...elevation.elevation1,
  };

  const onSparklineLayout = (event: LayoutChangeEvent) => setSparklineWidth(event.nativeEvent.layout.width);

  return (
    <View
      style={tileStyle}
      accessible
      accessibilityLabel={getSensorTileLabel({
        label,
        value,
        offline: state === 'offline',
        statusLabel: shownStatusLabel,
      })}
    >
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: TOP_ROW_GAP }}>
        <View
          style={{
            width: ICON_BOX_SIZE,
            height: ICON_BOX_SIZE,
            borderRadius: ICON_BOX_RADIUS,
            backgroundColor: colors.brand.soft,
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <Icon name={icon} size={ICON_SIZE} color={colors.brand.primary} />
        </View>
        {/* Espacio flexible: deja el punto de estado a la derecha. */}
        <View style={{ flex: 1 }} />
        <View
          style={{
            width: STATUS_DOT_SIZE,
            height: STATUS_DOT_SIZE,
            borderRadius: STATUS_DOT_SIZE / 2,
            backgroundColor: toneColor,
          }}
        />
      </View>

      <Text numberOfLines={1} style={[typography.titleLarge, { color: colors.text.primary }]}>
        {displayValue}
      </Text>
      <Text numberOfLines={1} style={[typography.caption, { color: colors.text.muted }]}>
        {label}
      </Text>

      {/* Decorativa: oculta para el lector de pantalla. */}
      <View
        onLayout={onSparklineLayout}
        accessibilityElementsHidden
        importantForAccessibility="no-hide-descendants"
        style={{ height: SPARKLINE_HEIGHT, opacity: state === 'offline' ? OFFLINE_SPARKLINE_OPACITY : 1 }}
      >
        {sparklineWidth > 0 && (
          <Svg width={sparklineWidth} height={SPARKLINE_HEIGHT}>
            <Polyline
              points={toPolylinePoints(
                getSparklinePoints(trend, sparklineWidth, SPARKLINE_BAND_HEIGHT, SPARKLINE_TOP),
              )}
              fill="none"
              stroke={toneColor}
              strokeWidth={SPARKLINE_STROKE_WIDTH}
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </Svg>
        )}
      </View>

      {/* Badge se alinea solo al inicio y ocupa solo su contenido. */}
      <Badge label={shownStatusLabel} tone={STATE_TONES[state]} />
    </View>
  );
}
