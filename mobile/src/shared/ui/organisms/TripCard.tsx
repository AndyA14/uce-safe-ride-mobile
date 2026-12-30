// Organismo TripCard del Figma: tarjeta de un viaje con la franja del color de la línea, ruta, estado,
// paradas, minutos que faltan y datos de salida, asientos y bus.
import { Pressable, Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import {
  Badge,
  getLineStyle,
  Icon,
  RouteBadge,
  type BadgeTone,
  type IconName,
  type RouteBadgeLine,
} from '@shared/ui/atoms';

import { getTripCardLabel } from './organismLabels';

export type TripCardProps = {
  /** Línea de la ruta: da el color de la franja y del RouteBadge. */
  line: RouteBadgeLine;
  /** Código de la ruta, por ejemplo "N1". */
  lineLabel: string;
  title: string;
  /** Texto del estado, por ejemplo "A tiempo". */
  statusLabel: string;
  statusTone: BadgeTone;
  originStop: string;
  destinationStop: string;
  /** Minutos que faltan; se muestran en grande con "Min" debajo. */
  etaMinutes: number;
  /** Texto bajo los minutos. Por defecto "Min"; Perfil del conductor usa "min", como en su frame del Figma. */
  etaUnit?: string;
  /** Hora de salida, por ejemplo "07:30". */
  departureTime: string;
  seatsTaken: number;
  seatsTotal: number;
  /** Texto de los asientos, si no es el de siempre ("18/30 asientos"). Por ejemplo "12/30 libres". */
  seatsLabel?: string;
  busNumber: string;
  /** No está en el Figma: si se pasa, la tarjeta se puede tocar. */
  onPress?: () => void;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const STRIPE_WIDTH = 6;
const CARD_BORDER_WIDTH = 1;
const BODY_PADDING = spacing.lg; // 16
const BODY_GAP = spacing.md; // 12
const TOP_ROW_GAP = spacing.sm; // 8
const MIDDLE_ROW_GAP = spacing.md; // 12
const STOPS_GAP = spacing.xs; // 4
const STOP_ROW_GAP = spacing.sm; // 8
const STOP_ICON_SIZE = 16;
const FACTS_GAP = 14; // no hay token para 14
// No está en el Figma: separación entre líneas si los 3 datos no caben en una (pantallas angostas).
const FACTS_ROW_GAP = spacing.xs; // 4
const FACT_GAP = 5; // no hay token para 5
const FACT_ICON_SIZE = 14;
// No está en el Figma: misma respuesta al toque que SegmentedControl y BottomNav.
const PRESSED_OPACITY = 0.85;

export function TripCard(props: TripCardProps) {
  const { colors, typography, radius, elevation } = useTheme();
  const { onPress } = props;

  // Dos capas: la exterior lleva sombra, radio y borde, sin recortar (el recorte podría cortar la sombra);
  // la interior lleva el mismo radio y recorta el contenido (la franja) a las esquinas redondeadas.
  const cardStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    borderRadius: radius.xl, // 28
    borderWidth: CARD_BORDER_WIDTH,
    borderColor: colors.border.divider,
    backgroundColor: colors.bg.surface,
    // Sombra del Figma: 0, 8, desenfoque 32, #0033A0 al 10 % (= elevation2).
    ...elevation.elevation2,
  };

  const content = (
    <View style={{ flexDirection: 'row', borderRadius: radius.xl, overflow: 'hidden' }}>
      {/* Franja del color de la línea, a todo el alto (el mismo color del RouteBadge). */}
      <View style={{ width: STRIPE_WIDTH, backgroundColor: getLineStyle(props.line, colors).background }} />

      <View style={{ flex: 1, padding: BODY_PADDING, gap: BODY_GAP }}>
        {/* Desviación del Figma: si el nombre no cabe completo (pantallas angostas), el estado pasa a una segunda línea
            en vez de cortar el nombre. El grupo no lleva flexShrink: si un solo hijo crece y se encoge, Yoga no lo mide
            (le da ancho base 0) y la fila nunca se parte. maxWidth evita que un nombre muy largo se salga; ahí usa 2 líneas. */}
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', gap: TOP_ROW_GAP }}>
          <View
            style={{ flexGrow: 1, flexShrink: 0, maxWidth: '100%', flexDirection: 'row', alignItems: 'center', gap: TOP_ROW_GAP }}
          >
            <RouteBadge line={props.line} label={props.lineLabel} />
            <Text numberOfLines={2} style={[typography.titleMedium, { flexShrink: 1, color: colors.text.primary }]}>
              {props.title}
            </Text>
          </View>
          <Badge label={props.statusLabel} tone={props.statusTone} />
        </View>

        <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: MIDDLE_ROW_GAP }}>
          <View style={{ flex: 1, gap: STOPS_GAP }}>
            <StopRow icon="circle-dot" iconColor={colors.status.success} label={props.originStop} />
            <StopRow icon="map-pin" iconColor={colors.status.danger} label={props.destinationStop} />
          </View>
          <View style={{ alignItems: 'flex-end' }}>
            <Text style={[typography.numericStat, { color: colors.brand.primary }]}>{props.etaMinutes}</Text>
            <Text style={[typography.overline, { color: colors.text.muted }]}>{props.etaUnit ?? 'Min'}</Text>
          </View>
        </View>

        {/* Desviación del Figma: en pantallas angostas los datos pasan a una segunda línea en vez de salirse. */}
        <View
          style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', columnGap: FACTS_GAP, rowGap: FACTS_ROW_GAP }}
        >
          <Fact icon="clock" label={`Sale ${props.departureTime}`} />
          <Fact icon="armchair" label={props.seatsLabel ?? `${props.seatsTaken}/${props.seatsTotal} asientos`} />
          <Fact icon="bus-front" label={`Bus ${props.busNumber}`} />
        </View>
      </View>
    </View>
  );

  // Frase que lee el lector de pantalla en lugar de cada texto suelto.
  const a11yLabel = getTripCardLabel(props);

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

// Fila de una parada: ícono de color y nombre.
function StopRow({ icon, iconColor, label }: { icon: IconName; iconColor: string; label: string }) {
  const { colors, typography } = useTheme();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: STOP_ROW_GAP }}>
      <Icon name={icon} size={STOP_ICON_SIZE} color={iconColor} />
      <Text style={[typography.labelMedium, { color: colors.text.primary }]}>{label}</Text>
    </View>
  );
}

// Dato de la fila inferior: ícono y texto pequeños, en gris.
function Fact({ icon, label }: { icon: IconName; label: string }) {
  const { colors, typography } = useTheme();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: FACT_GAP }}>
      <Icon name={icon} size={FACT_ICON_SIZE} color={colors.text.muted} />
      <Text style={[typography.caption, { color: colors.text.muted }]}>{label}</Text>
    </View>
  );
}
