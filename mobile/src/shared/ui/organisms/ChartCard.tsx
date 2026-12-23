// Organismo ChartCard del Figma: tarjeta con título, variación y una gráfica de barras con su etiqueta debajo.
// La barra destacada lleva un degradado; las demás, el color suave de marca.
import { Text, View, type ViewStyle } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';

import { spacing, useTheme } from '@shared/theme';
import { Badge } from '@shared/ui/atoms';

import { getBarHeights, getHighlightIndex } from './chartMath';
import { getChartCardLabel } from './organismLabels';

export type ChartCardDatum = { label: string; value: number };

export type ChartCardProps = {
  title: string;
  subtitle: string;
  data: ChartCardDatum[];
  /** Por ejemplo "+12%". Si no llega, no se muestra el Badge. */
  deltaLabel?: string;
  /** Desviación del Figma (allí siempre es verde): una caída no puede mostrarse en verde. Por defecto 'success'. */
  deltaTone?: 'success' | 'warning' | 'danger';
  /** Barra destacada. Por defecto, la de mayor valor. */
  highlightIndex?: number;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CARD_PADDING = 18; // no hay token para 18
const CARD_GAP = 14; // no hay token para 14
const CARD_BORDER_WIDTH = 1;
const TOP_ROW_GAP = spacing.sm; // 8
const TEXTS_GAP = spacing['2xs']; // 2
const CHART_HEIGHT = 120;
const CHART_GAP = 10; // no hay token para 10
const BAR_WIDTH = 26;
const BAR_LABEL_GAP = 6;
// Desviación del Figma: allí la barra más alta mide 110 y el área de 120 la recorta 12 px.
// Se escala para que quepa entera: 120 de área menos 22 de etiqueta (16 de interlineado) y separación (6).
const BAR_MAX_HEIGHT = 98;
const BAR_MIN_HEIGHT = 4;
// Degradado vertical de la barra destacada: de arriba abajo.
const HIGHLIGHT_GRADIENT_START = { x: 0.5, y: 0 };
const HIGHLIGHT_GRADIENT_END = { x: 0.5, y: 1 };

export function ChartCard({ title, subtitle, data, deltaLabel, deltaTone = 'success', highlightIndex }: ChartCardProps) {
  const { colors, typography, radius, elevation } = useTheme();

  const values = data.map((datum) => datum.value);
  const heights = getBarHeights(values, BAR_MAX_HEIGHT, BAR_MIN_HEIGHT);
  const highlighted = getHighlightIndex(values, highlightIndex);

  const cardStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    gap: CARD_GAP,
    padding: CARD_PADDING,
    borderRadius: radius.xl, // 28
    borderWidth: CARD_BORDER_WIDTH,
    borderColor: colors.border.divider,
    backgroundColor: colors.bg.surface,
    // Sombra del Figma: 0, 1, desenfoque 2, #0F172A al 6 % (= elevation1).
    ...elevation.elevation1,
  };

  return (
    <View style={cardStyle} accessible accessibilityLabel={getChartCardLabel({ title, subtitle, deltaLabel, data })}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: TOP_ROW_GAP }}>
        {/* Ocupa el espacio que queda. */}
        <View style={{ flex: 1, gap: TEXTS_GAP }}>
          <Text style={[typography.titleMedium, { color: colors.text.primary }]}>{title}</Text>
          <Text style={[typography.caption, { color: colors.text.muted }]}>{subtitle}</Text>
        </View>
        {/* Envuelto en un View: Badge se alinea arriba (alignSelf flex-start) y le gana al centrado de la fila.
            Ternario con null: con deltaLabel "" un && dejaría un texto suelto y React Native daría error. */}
        {deltaLabel ? (
          <View>
            <Badge label={deltaLabel} tone={deltaTone} />
          </View>
        ) : null}
      </View>

      {/* Barras y etiquetas: decorativas, la frase de la tarjeta ya las lee. */}
      <View
        accessibilityElementsHidden
        importantForAccessibility="no-hide-descendants"
        style={{ height: CHART_HEIGHT, flexDirection: 'row', alignItems: 'flex-end', gap: CHART_GAP }}
      >
        {data.map((datum, index) => {
          const isHighlighted = index === highlighted;
          const barStyle: ViewStyle = { width: BAR_WIDTH, height: heights[index], borderRadius: radius.sm };

          return (
            <View key={`${datum.label}-${index}`} style={{ flex: 1, alignItems: 'center', gap: BAR_LABEL_GAP }}>
              {isHighlighted ? (
                <LinearGradient
                  colors={[colors.status.info, colors.brand.primary]}
                  start={HIGHLIGHT_GRADIENT_START}
                  end={HIGHLIGHT_GRADIENT_END}
                  style={barStyle}
                />
              ) : (
                <View style={[barStyle, { backgroundColor: colors.brand.soft }]} />
              )}
              <Text
                style={[
                  typography.caption,
                  { color: isHighlighted ? colors.text.primary : colors.text.muted, textAlign: 'center' },
                ]}
              >
                {datum.label}
              </Text>
            </View>
          );
        })}
      </View>
    </View>
  );
}
