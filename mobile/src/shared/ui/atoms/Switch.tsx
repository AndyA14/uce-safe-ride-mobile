// Átomo Switch del Figma: interruptor de 2 estados. Dibujado a mano (no el nativo) para que se vea igual en Android y iOS.
import { Pressable, View, type ViewStyle } from 'react-native';

import { useTheme } from '@shared/theme';

export type SwitchProps = {
  value: boolean;
  onValueChange: (value: boolean) => void;
  /** No está en el Figma: se muestra con opacidad 0.5 y no responde al toque. */
  disabled?: boolean;
  /** Obligatoria: el interruptor no tiene texto y el lector de pantalla necesita qué anunciar. */
  accessibilityLabel: string;
};

// Valores del Figma que no tienen token en el tema.
const TRACK_WIDTH = 52;
const TRACK_HEIGHT = 32;
const TRACK_RADIUS = 16;
const TRACK_PADDING_HORIZONTAL = 3;
const THUMB_SIZE = 26;
// En el Figma la perilla es blanca y no tiene variable de color.
const THUMB_COLOR = '#FFFFFF';
const DISABLED_OPACITY = 0.5;

export function Switch({ value, onValueChange, disabled = false, accessibilityLabel }: SwitchProps) {
  const { colors, radius } = useTheme();

  const trackStyle: ViewStyle = {
    width: TRACK_WIDTH,
    height: TRACK_HEIGHT,
    borderRadius: TRACK_RADIUS,
    paddingHorizontal: TRACK_PADDING_HORIZONTAL,
    // Perilla centrada verticalmente; a la izquierda si está apagado y a la derecha si está encendido. Sin animación.
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: value ? 'flex-end' : 'flex-start',
    backgroundColor: value ? colors.brand.primary : colors.border.default,
    ...(disabled && { opacity: DISABLED_OPACITY }),
  };

  return (
    <Pressable
      onPress={() => onValueChange(!value)}
      disabled={disabled}
      accessibilityRole="switch"
      accessibilityLabel={accessibilityLabel}
      accessibilityState={{ checked: value, disabled }}
      style={trackStyle}
    >
      <View style={{ width: THUMB_SIZE, height: THUMB_SIZE, borderRadius: radius.full, backgroundColor: THUMB_COLOR }} />
    </Pressable>
  );
}
