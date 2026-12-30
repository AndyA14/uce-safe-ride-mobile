// Átomo IconButton del Figma: botón cuadrado solo con un ícono, 4 variantes. Colores, radio y sombra salen del tema.
import { Pressable, type ViewStyle } from 'react-native';

import { useTheme, type ColorTokens, type ElevationToken } from '@shared/theme';

import { Icon, type IconName } from './Icon';

export type IconButtonVariant = 'surface' | 'on-brand' | 'primary' | 'accent';

export type IconButtonProps = {
  icon: IconName;
  onPress?: () => void;
  /** Por defecto 'surface'. */
  variant?: IconButtonVariant;
  /** Lado del botón. Por defecto 44; el Figma usa 48 en el botón del asistente de Rutas. El ícono no cambia. */
  size?: 44 | 48;
  /** Rellena y pinta el ícono de este color, como la estrella de favorita. */
  iconFill?: string;
  /** Obligatoria: el botón no tiene texto y el lector de pantalla necesita qué anunciar. */
  accessibilityLabel: string;
  /** No está en el Figma: se muestra con opacidad 0.5 y no responde al toque. */
  disabled?: boolean;
};

// Valores del Figma que no tienen token en el tema.
const DEFAULT_BUTTON_SIZE = 44;
const ICON_SIZE = 20;
const BORDER_WIDTH = 1;
const PRESSED_OPACITY = 0.85;
const DISABLED_OPACITY = 0.5;

type VariantStyle = { background: string; foreground: string; border?: string; shadow?: ElevationToken };

// Relleno, color del ícono, borde y sombra de cada variante.
function getVariantStyle(variant: IconButtonVariant, colors: ColorTokens): VariantStyle {
  switch (variant) {
    case 'surface':
      return { background: colors.bg.surface, foreground: colors.text.primary, shadow: 'elevation2' };
    case 'on-brand':
      return { background: colors.bg.onBrand1, foreground: colors.text.onBrand, border: colors.bg.onBrand2 };
    case 'primary':
      return { background: colors.brand.primary, foreground: colors.brand.onPrimary };
    case 'accent':
      return { background: colors.status.warning, foreground: colors.status.onWarning };
  }
}

export function IconButton({
  icon,
  onPress,
  variant = 'surface',
  size = DEFAULT_BUTTON_SIZE,
  iconFill,
  accessibilityLabel,
  disabled = false,
}: IconButtonProps) {
  const { colors, radius, elevation } = useTheme();
  const variantStyle = getVariantStyle(variant, colors);

  const containerStyle: ViewStyle = {
    width: size,
    height: size,
    borderRadius: radius.md,
    backgroundColor: variantStyle.background,
    // Ícono centrado.
    alignItems: 'center',
    justifyContent: 'center',
    ...(variantStyle.border && { borderWidth: BORDER_WIDTH, borderColor: variantStyle.border }),
    ...(variantStyle.shadow && elevation[variantStyle.shadow]),
  };

  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      accessibilityRole="button"
      accessibilityLabel={accessibilityLabel}
      accessibilityState={{ disabled }}
      style={({ pressed }) => [
        containerStyle,
        pressed && { opacity: PRESSED_OPACITY },
        disabled && { opacity: DISABLED_OPACITY },
      ]}
    >
      {/* El ícono es decorativo: la etiqueta la lleva el botón. */}
      <Icon name={icon} size={ICON_SIZE} color={iconFill ?? variantStyle.foreground} fill={iconFill} />
    </Pressable>
  );
}
