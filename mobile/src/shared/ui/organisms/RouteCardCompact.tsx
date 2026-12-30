// Organismo RouteCardCompact del Figma: tarjeta pequeña de una ruta para carruseles,
// con su código, favorita, título, uso y cuándo pasa el próximo bus.
import { Pressable, Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Icon, RouteBadge, type RouteBadgeLine } from '@shared/ui/atoms';

import { getRouteCardCompactLabel } from './organismLabels';

export type RouteCardCompactProps = {
  line: RouteBadgeLine;
  /** Código de la ruta, por ejemplo "N1". */
  lineLabel: string;
  title: string;
  /** Por ejemplo "Usada 14 veces este mes". Hasta 2 líneas. */
  subtitle: string;
  /** Minutos para el próximo bus. */
  etaMinutes: number;
  /** Si es true, se muestra la estrella (en el Figma siempre aparece). */
  isFavorite?: boolean;
  /**
   * No está en el Figma: sin el hueco de la fila superior, para pantallas con poco alto (horizontal y 1:1).
   * Mide 140 en lugar de 230, lo mismo que TripCard. Solo cambian el alto y las separaciones.
   */
  compact?: boolean;
  /** No está en el Figma: si se pasa, la tarjeta se puede tocar. */
  onPress?: () => void;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
// Ancho fijo: es una tarjeta de carrusel.
const CARD_WIDTH = 200;
// Alto mínimo y no fijo: con letra grande la tarjeta crece en vez de cortar el texto.
const CARD_MIN_HEIGHT = 230;
const CARD_GAP = 10; // no hay token para 10
const CARD_PADDING = spacing.lg; // 16
const CARD_BORDER_WIDTH = 1;
// Medidas de `compact`: con estas dos la tarjeta mide 140.
const COMPACT_CARD_GAP = 6;
const COMPACT_CARD_PADDING_VERTICAL = 15;
const TOP_ROW_GAP = 6; // no hay token para 6
const STAR_SIZE = 18;
const PILL_GAP = 6;
const PILL_PADDING_VERTICAL = 6;
const PILL_PADDING_HORIZONTAL = 10;
const PILL_RADIUS = 10; // no hay token para 10
const PILL_ICON_SIZE = 14;
// No está en el Figma: misma respuesta al toque que TripCard.
const PRESSED_OPACITY = 0.85;

export function RouteCardCompact(props: RouteCardCompactProps) {
  const { line, lineLabel, title, subtitle, etaMinutes, isFavorite = false, compact = false, onPress } = props;
  const { colors, typography, radius, elevation } = useTheme();

  const cardStyle: ViewStyle = {
    width: CARD_WIDTH,
    minHeight: compact ? undefined : CARD_MIN_HEIGHT,
    gap: compact ? COMPACT_CARD_GAP : CARD_GAP,
    paddingHorizontal: CARD_PADDING,
    paddingVertical: compact ? COMPACT_CARD_PADDING_VERTICAL : CARD_PADDING,
    borderRadius: radius.xl, // 28
    borderWidth: CARD_BORDER_WIDTH,
    borderColor: colors.border.divider,
    backgroundColor: colors.bg.surface,
    // Sombra del Figma: 0, 8, desenfoque 32, #0033A0 al 10 % (= elevation2).
    ...elevation.elevation2,
  };

  const content = (
    <>
      {/* Ocupa el alto libre (100 en el Figma): así la tarjeta mide lo mismo con 1 o 2 líneas de texto. */}
      <View style={{ flexGrow: 1, flexDirection: 'row', alignItems: 'center', gap: TOP_ROW_GAP }}>
        <RouteBadge line={line} label={lineLabel} />
        {/* Espacio flexible: deja la estrella a la derecha. */}
        <View style={{ flex: 1 }} />
        {/* Desviación del Figma: la estrella solo aparece si la ruta es favorita. */}
        {isFavorite && (
          <Icon name="star" size={STAR_SIZE} color={colors.status.warning} fill={colors.status.warning} />
        )}
      </View>

      <Text numberOfLines={1} style={[typography.titleMedium, { color: colors.text.primary }]}>
        {title}
      </Text>
      <Text numberOfLines={2} style={[typography.caption, { color: colors.text.muted }]}>
        {subtitle}
      </Text>

      {/* Píldora: ocupa solo su contenido. */}
      <View
        style={{
          alignSelf: 'flex-start',
          flexDirection: 'row',
          alignItems: 'center',
          gap: PILL_GAP,
          paddingVertical: PILL_PADDING_VERTICAL,
          paddingHorizontal: PILL_PADDING_HORIZONTAL,
          borderRadius: PILL_RADIUS,
          backgroundColor: colors.brand.soft,
        }}
      >
        <Icon name="clock" size={PILL_ICON_SIZE} color={colors.brand.primary} />
        <Text style={[typography.labelSmall, { color: colors.brand.primary }]}>Próximo en {etaMinutes} min</Text>
      </View>
    </>
  );

  const a11yLabel = getRouteCardCompactLabel(props);

  if (!onPress) {
    return (
      <View style={cardStyle} accessible accessibilityLabel={a11yLabel}>
        {content}
      </View>
    );
  }

  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={a11yLabel}
      style={({ pressed }) => [cardStyle, pressed && { opacity: PRESSED_OPACITY }]}
    >
      {content}
    </Pressable>
  );
}
