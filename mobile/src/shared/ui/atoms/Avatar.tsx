// Átomo Avatar del Figma: cuadrado redondeado con una letra, degradado y borde blanco, 3 tamaños. Colores, texto y sombra salen del tema.
import { Text, type ViewStyle } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';

import { useTheme, type TypographyVariant } from '@shared/theme';

export type AvatarSize = 'sm' | 'md' | 'lg';

export type AvatarProps = {
  /** Se muestra su primera letra en mayúscula; si está vacío, "?". */
  name: string;
  /** Por defecto 'md'. */
  size?: AvatarSize;
  /** Si se pasa, el lector de pantalla anuncia el avatar; si no, es decorativo. */
  accessibilityLabel?: string;
  /** Colores del degradado, de arriba a la izquierda a abajo a la derecha. Por defecto, los de la marca. */
  gradient?: readonly [string, string];
};

// Valores del Figma que no tienen token en el tema.
const RADIUS_SM = 10;
const RADIUS_LG = 24;
// En el Figma el borde es blanco y no tiene variable de color.
const BORDER_COLOR = '#FFFFFF';
const FALLBACK_LETTER = '?';
// Degradado en diagonal: de la esquina superior izquierda a la inferior derecha.
const GRADIENT_START = { x: 0, y: 0 };
const GRADIENT_END = { x: 1, y: 1 };

type SizeStyle = { side: number; radius: number; border: number; text: TypographyVariant };

// Primera letra en mayúscula (Array.from para no cortar letras de dos unidades, como algunos emojis).
function getInitial(name: string): string {
  const first = Array.from(name.trim())[0];
  return first ? first.toUpperCase() : FALLBACK_LETTER;
}

export function Avatar({ name, size = 'md', accessibilityLabel, gradient }: AvatarProps) {
  const { colors, typography, radius, elevation } = useTheme();

  // Medidas de cada tamaño.
  const sizeStyles: Record<AvatarSize, SizeStyle> = {
    sm: { side: 32, radius: RADIUS_SM, border: 2, text: 'labelSmall' },
    md: { side: 44, radius: radius.md, border: 3, text: 'labelLarge' },
    lg: { side: 76, radius: RADIUS_LG, border: 3, text: 'displayLarge' },
  };
  const sizeStyle = sizeStyles[size];

  const containerStyle: ViewStyle = {
    width: sizeStyle.side,
    height: sizeStyle.side,
    borderRadius: sizeStyle.radius,
    borderWidth: sizeStyle.border,
    borderColor: BORDER_COLOR,
    // Letra centrada.
    alignItems: 'center',
    justifyContent: 'center',
    ...elevation.elevation2,
  };

  // Decorativo por defecto: oculto para el lector de pantalla.
  const a11y = accessibilityLabel
    ? { accessible: true, accessibilityRole: 'image' as const, accessibilityLabel }
    : { accessibilityElementsHidden: true, importantForAccessibility: 'no-hide-descendants' as const };

  return (
    <LinearGradient
      colors={gradient ?? [colors.brand.mid, colors.brand.primary]}
      start={GRADIENT_START}
      end={GRADIENT_END}
      style={containerStyle}
      {...a11y}
    >
      <Text style={[typography[sizeStyle.text], { color: colors.text.onBrand }]}>{getInitial(name)}</Text>
    </LinearGradient>
  );
}
