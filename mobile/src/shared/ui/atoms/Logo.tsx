// Átomo Logo/UCE del Figma: escudo de la Universidad Central del Ecuador dentro de un círculo blanco.
import { Image, View, type ViewStyle } from 'react-native';

const logoUce = require('../../../../assets/logo-uce.png');

export type LogoProps = {
  /** Lado del círculo en px. Por defecto 64. */
  size?: number;
  /** Por defecto "Escudo de la Universidad Central del Ecuador". */
  accessibilityLabel?: string;
};

// Valores del Figma que no tienen token en el tema.
const DEFAULT_SIZE = 64;
// En el Figma el fondo es blanco y no tiene variable de color.
const BACKGROUND_COLOR = '#FFFFFF';
const DEFAULT_ACCESSIBILITY_LABEL = 'Escudo de la Universidad Central del Ecuador';

export function Logo({ size = DEFAULT_SIZE, accessibilityLabel = DEFAULT_ACCESSIBILITY_LABEL }: LogoProps) {
  // Círculo perfecto: el radio es la mitad del lado.
  const containerStyle: ViewStyle = {
    width: size,
    height: size,
    borderRadius: size / 2,
    overflow: 'hidden',
    backgroundColor: BACKGROUND_COLOR,
  };

  return (
    <View style={containerStyle} accessible accessibilityRole="image" accessibilityLabel={accessibilityLabel}>
      {/* contain: muestra el escudo completo sin recortarlo ni deformarlo. */}
      <Image source={logoUce} resizeMode="contain" style={{ width: size, height: size }} />
    </View>
  );
}
