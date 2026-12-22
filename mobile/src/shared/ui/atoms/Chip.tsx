// Átomo Chip del Figma: píldora seleccionable con ícono opcional y texto, 2 estados. Colores, texto, radio y sombra salen del tema.
import { Pressable, Text, type ViewStyle } from 'react-native';

import { useTheme } from '@shared/theme';

import { Icon, type IconName } from './Icon';

export type ChipProps = {
  label: string;
  /** Por defecto false. */
  selected?: boolean;
  /** Ícono a la izquierda del texto, del mismo color que el texto. */
  icon?: IconName;
  onPress?: () => void;
  /** No está en el Figma: se muestra con opacidad 0.5 y no responde al toque. */
  disabled?: boolean;
};

// Valores del Figma que no tienen token en el tema.
const MIN_HEIGHT = 44;
const PADDING_VERTICAL = 9;
const PADDING_RIGHT = 16;
const PADDING_LEFT_WITH_ICON = 14;
// Sin ícono, el padding izquierdo iguala al derecho para que quede simétrico.
const PADDING_LEFT_WITHOUT_ICON = PADDING_RIGHT;
const ICON_GAP = 6;
const ICON_SIZE = 16;
const BORDER_WIDTH = 1;
const TRANSPARENT = 'transparent';
const PRESSED_OPACITY = 0.85;
const DISABLED_OPACITY = 0.5;

export function Chip({ label, selected = false, icon, onPress, disabled = false }: ChipProps) {
  const { colors, typography, radius, elevation } = useTheme();
  const foreground = selected ? colors.brand.onPrimary : colors.text.primary;

  const containerStyle: ViewStyle = {
    // Se ajusta a su contenido: ícono y texto en fila, centrados verticalmente.
    alignSelf: 'flex-start',
    flexDirection: 'row',
    alignItems: 'center',
    gap: ICON_GAP,
    minHeight: MIN_HEIGHT,
    paddingTop: PADDING_VERTICAL,
    paddingBottom: PADDING_VERTICAL,
    paddingRight: PADDING_RIGHT,
    paddingLeft: icon ? PADDING_LEFT_WITH_ICON : PADDING_LEFT_WITHOUT_ICON,
    borderRadius: radius.full,
    // El borde existe en los dos estados para que el chip no cambie de tamaño al seleccionarlo.
    borderWidth: BORDER_WIDTH,
    borderColor: selected ? TRANSPARENT : colors.border.divider,
    backgroundColor: selected ? colors.brand.primary : colors.bg.surface,
    ...(selected && elevation.glowPrimary),
  };

  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      accessibilityRole="button"
      accessibilityState={{ selected, disabled }}
      style={({ pressed }) => [
        containerStyle,
        pressed && { opacity: PRESSED_OPACITY },
        disabled && { opacity: DISABLED_OPACITY },
      ]}
    >
      {icon && <Icon name={icon} size={ICON_SIZE} color={foreground} />}
      <Text style={[typography.labelMedium, { color: foreground }]}>{label}</Text>
    </Pressable>
  );
}
