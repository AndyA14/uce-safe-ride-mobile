// Átomo Button del Figma: 6 variantes × 2 tamaños. Colores, texto, radios y sombras salen del tema.
import { Pressable, Text, type ViewStyle } from 'react-native';

import { useTheme, type ColorTokens, type ElevationToken, type RadiusToken, type TypographyVariant } from '@shared/theme';

import { Icon, type IconName } from './Icon';

export type ButtonVariant = 'primary' | 'accent' | 'secondary' | 'on-dark' | 'danger' | 'success';
export type ButtonSize = 'lg' | 'md';

export type ButtonProps = {
  label: string;
  onPress?: () => void;
  /** Por defecto 'primary'. */
  variant?: ButtonVariant;
  /** Por defecto 'lg'. */
  size?: ButtonSize;
  /** Ícono a la izquierda del texto, del mismo color que el texto. */
  icon?: IconName;
  /** Ocupa todo el ancho disponible. Por defecto true en lg y false en md. */
  fullWidth?: boolean;
  /** No está en el Figma: se muestra con opacidad 0.5 y no responde al toque. */
  disabled?: boolean;
  /** Por defecto, el mismo texto del botón. */
  accessibilityLabel?: string;
};

// Valores del Figma que no tienen token en el tema.
const ICON_GAP = 10;
const PADDING_HORIZONTAL = 20;
const BORDER_WIDTH = 1;
const PRESSED_OPACITY = 0.85;
const DISABLED_OPACITY = 0.5;

// Medidas de cada tamaño.
const sizeStyles: Record<ButtonSize, { height: number; radius: RadiusToken; text: TypographyVariant; icon: number }> = {
  lg: { height: 56, radius: 'lg', text: 'labelLarge', icon: 22 },
  md: { height: 44, radius: 'md', text: 'labelMedium', icon: 18 },
};

type VariantStyle = { background: string; foreground: string; border?: string; shadow?: ElevationToken };

// Relleno, color del texto/ícono, borde y sombra de cada variante.
function getVariantStyle(variant: ButtonVariant, colors: ColorTokens): VariantStyle {
  switch (variant) {
    case 'primary':
      return { background: colors.brand.primary, foreground: colors.brand.onPrimary, shadow: 'glowPrimary' };
    case 'accent':
      return { background: colors.status.warning, foreground: colors.status.onWarning, shadow: 'glowAccent' };
    case 'secondary':
      return {
        background: colors.bg.surface,
        foreground: colors.text.primary,
        border: colors.border.divider,
        shadow: 'elevation1',
      };
    case 'on-dark':
      return { background: colors.text.onBrand, foreground: colors.brand.primary, shadow: 'elevation3' };
    case 'danger':
      return { background: colors.status.danger, foreground: colors.status.onDanger };
    case 'success':
      return { background: colors.status.success, foreground: colors.status.onSuccess };
  }
}

export function Button({
  label,
  onPress,
  variant = 'primary',
  size = 'lg',
  icon,
  fullWidth = size === 'lg',
  disabled = false,
  accessibilityLabel,
}: ButtonProps) {
  const { colors, typography, radius, elevation } = useTheme();
  const sizeStyle = sizeStyles[size];
  const variantStyle = getVariantStyle(variant, colors);

  const containerStyle: ViewStyle = {
    height: sizeStyle.height,
    borderRadius: radius[sizeStyle.radius],
    paddingHorizontal: PADDING_HORIZONTAL,
    // Contenido centrado en fila: ícono a la izquierda y texto.
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: ICON_GAP,
    backgroundColor: variantStyle.background,
    // lg: todo el ancho; md: se ajusta a su contenido.
    alignSelf: fullWidth ? 'stretch' : 'flex-start',
    ...(variantStyle.border && { borderWidth: BORDER_WIDTH, borderColor: variantStyle.border }),
    ...(variantStyle.shadow && elevation[variantStyle.shadow]),
  };

  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      accessibilityRole="button"
      accessibilityLabel={accessibilityLabel ?? label}
      accessibilityState={{ disabled }}
      style={({ pressed }) => [
        containerStyle,
        pressed && { opacity: PRESSED_OPACITY },
        disabled && { opacity: DISABLED_OPACITY },
      ]}
    >
      {icon && <Icon name={icon} size={sizeStyle.icon} color={variantStyle.foreground} />}
      <Text style={[typography[sizeStyle.text], { color: variantStyle.foreground }]}>{label}</Text>
    </Pressable>
  );
}
