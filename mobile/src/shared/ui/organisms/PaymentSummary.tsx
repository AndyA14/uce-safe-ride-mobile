// Organismo PaymentSummary del Figma: resumen del viaje que se paga (ruta, salida, paradas, zona y precio).
// Colores, texto y radio salen del tema. Sin sombra ni línea divisoria en el Figma.
import { Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { RouteBadge, type RouteBadgeLine } from '@shared/ui/atoms';

import { getPaymentSummaryLabel } from './organismLabels';

export type PaymentSummaryProps = {
  line: RouteBadgeLine;
  /** Código de la ruta, por ejemplo "N1". */
  lineLabel: string;
  /** Por ejemplo "Ruta Norte · sale 06:30". */
  title: string;
  /** Por ejemplo "La Prensa → UCE Ciudadela · asiento 14". Hasta 2 líneas. */
  detail: string;
  /** Por ejemplo "Zona 1 · urbano". */
  zoneLabel: string;
  /** Ya formateado, por ejemplo "$0,60": el componente no formatea dinero. */
  priceLabel: string;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CARD_GAP = 10; // no hay token para 10
const CARD_PADDING = spacing.lg; // 16
const CARD_BORDER_WIDTH = 1;
const ROUTE_ROW_GAP = 10; // no hay token para 10
const TEXTS_GAP = spacing['2xs']; // 2

export function PaymentSummary(props: PaymentSummaryProps) {
  const { line, lineLabel, title, detail, zoneLabel, priceLabel } = props;
  const { colors, typography, radius } = useTheme();

  // Una sola capa: sin sombra, así que el recorte no corta nada.
  const cardStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    alignItems: 'stretch',
    gap: CARD_GAP,
    padding: CARD_PADDING,
    borderRadius: radius.lg, // 20
    borderWidth: CARD_BORDER_WIDTH,
    borderColor: colors.border.default,
    backgroundColor: colors.bg.surface,
    overflow: 'hidden',
  };

  return (
    <View style={cardStyle} accessible accessibilityLabel={getPaymentSummaryLabel(props)}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: ROUTE_ROW_GAP }}>
        <RouteBadge line={line} label={lineLabel} />
        {/* Ocupa el espacio que queda. */}
        <View style={{ flex: 1, gap: TEXTS_GAP }}>
          <Text numberOfLines={1} style={[typography.labelLarge, { color: colors.text.primary }]}>
            {title}
          </Text>
          <Text numberOfLines={2} style={[typography.caption, { color: colors.text.muted }]}>
            {detail}
          </Text>
        </View>
      </View>

      {/* Zona a la izquierda y precio a la derecha. */}
      <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}>
        <Text style={[typography.bodyMedium, { color: colors.text.muted }]}>{zoneLabel}</Text>
        <Text style={[typography.numericStat, { color: colors.text.primary }]}>{priceLabel}</Text>
      </View>
    </View>
  );
}
