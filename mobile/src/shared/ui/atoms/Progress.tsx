// Átomo Progress del Figma: barra horizontal con relleno en degradado. Colores salen del tema.
import { View, type ViewStyle } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';

import { useTheme } from '@shared/theme';

export type ProgressProps = {
  /** De 0 a 1. Los valores fuera de ese rango se ajustan al más cercano. */
  value: number;
};

// Valores del Figma que no tienen token en el tema.
const BAR_HEIGHT = 8;
const BAR_RADIUS = 4;
// Degradado horizontal: de izquierda a derecha.
const GRADIENT_START = { x: 0, y: 0 };
const GRADIENT_END = { x: 1, y: 0 };

// Limita el valor entre 0 y 1 (un valor que no es número cuenta como 0).
function clamp(value: number): number {
  if (!Number.isFinite(value)) return value === Infinity ? 1 : 0;
  return Math.min(1, Math.max(0, value));
}

export function Progress({ value }: ProgressProps) {
  const { colors } = useTheme();
  const percent = clamp(value) * 100;

  const trackStyle: ViewStyle = {
    // Ocupa todo el ancho disponible.
    alignSelf: 'stretch',
    height: BAR_HEIGHT,
    borderRadius: BAR_RADIUS,
    overflow: 'hidden',
    backgroundColor: colors.bg.surfaceAlt,
  };

  return (
    <View
      style={trackStyle}
      accessible
      accessibilityRole="progressbar"
      accessibilityValue={{ min: 0, max: 100, now: Math.round(percent) }}
    >
      {/* Relleno: ancho proporcional al valor. Sin animación. */}
      <LinearGradient
        colors={[colors.brand.primary, colors.status.info]}
        start={GRADIENT_START}
        end={GRADIENT_END}
        style={{ width: `${percent}%`, height: BAR_HEIGHT, borderRadius: BAR_RADIUS }}
      />
    </View>
  );
}
