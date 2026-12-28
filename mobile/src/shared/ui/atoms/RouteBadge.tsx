// Átomo RouteBadge del Figma: etiqueta con el código de una ruta, 4 líneas. Colores, texto y radio salen del tema.
import { Text, View, type ViewStyle } from 'react-native';

import { useTheme, type ColorTokens } from '@shared/theme';

import { Icon } from './Icon';

export type RouteBadgeLine = 'N' | 'S' | 'V' | 'C';

export type RouteBadgeProps = {
  /** Solo cambia el color. */
  line: RouteBadgeLine;
  /** Código de la ruta, por ejemplo "N1". Lo decide quien usa el componente. */
  label: string;
  /** Por defecto, el mismo texto de la etiqueta. */
  accessibilityLabel?: string;
  /** No está en el Figma: cuánto puede crecer el texto con la letra grande del sistema. Por defecto, sin tope. */
  maxFontSizeMultiplier?: number;
};

// Valores del Figma que no tienen token en el tema.
const PADDING_VERTICAL = 4;
const PADDING_RIGHT = 10;
const PADDING_LEFT = 8;
const ICON_GAP = 4;
const ICON_SIZE = 14;

type LineStyle = { background: string; foreground: string };

// Relleno y color del ícono y del texto de cada línea.
// Exportada para que TripCard pinte su franja con el mismo color de la línea.
export function getLineStyle(line: RouteBadgeLine, colors: ColorTokens): LineStyle {
  switch (line) {
    case 'N':
      return { background: colors.status.info, foreground: colors.status.onInfo };
    case 'S':
      return { background: colors.status.warning, foreground: colors.status.onWarning };
    case 'V':
      return { background: colors.status.success, foreground: colors.status.onSuccess };
    case 'C':
      return { background: colors.status.danger, foreground: colors.status.onDanger };
  }
}

export function RouteBadge({ line, label, accessibilityLabel, maxFontSizeMultiplier }: RouteBadgeProps) {
  const { colors, typography, radius } = useTheme();
  const lineStyle = getLineStyle(line, colors);

  const containerStyle: ViewStyle = {
    // Se ajusta a su contenido: ícono y texto en fila, centrados verticalmente.
    alignSelf: 'flex-start',
    flexDirection: 'row',
    alignItems: 'center',
    gap: ICON_GAP,
    paddingTop: PADDING_VERTICAL,
    paddingBottom: PADDING_VERTICAL,
    paddingRight: PADDING_RIGHT,
    paddingLeft: PADDING_LEFT,
    borderRadius: radius.sm,
    backgroundColor: lineStyle.background,
  };

  return (
    <View style={containerStyle} accessible accessibilityRole="text" accessibilityLabel={accessibilityLabel ?? label}>
      {/* El ícono es decorativo: la etiqueta la lleva el contenedor. */}
      <Icon name="bus-front" size={ICON_SIZE} color={lineStyle.foreground} />
      <Text maxFontSizeMultiplier={maxFontSizeMultiplier} style={[typography.labelSmall, { color: lineStyle.foreground }]}>
        {label}
      </Text>
    </View>
  );
}
