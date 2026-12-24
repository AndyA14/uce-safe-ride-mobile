// Organismo Toast del Figma (frames Overlay/Aviso · …): cápsula oscura con un ícono y un texto.
// Los 17 avisos del Figma tienen la misma forma: solo cambian el ícono y el texto.
// La posición y el ancho máximo en pantalla los pone ToastProvider, no este componente.
import { Text, View, type BoxShadowValue, type ViewStyle } from 'react-native';

import { fontFamily, spacing, useTheme } from '@shared/theme';
import { Icon, type IconName } from '@shared/ui/atoms';

export type ToastProps = {
  icon: IconName;
  message: string;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
// Con una línea mide 48: 14 arriba + 20 (ícono y alto de línea del texto) + 14 abajo.
const TOAST_RADIUS = 18; // no hay token para 18
const TOAST_PADDING_LEFT = spacing.lg; // 16
const TOAST_PADDING_RIGHT = 18; // no hay token para 18
const TOAST_PADDING_VERTICAL = 14; // no hay token para 14
const TOAST_GAP = spacing.md; // 12
const ICON_SIZE = 20;
// Fondo del Figma #0F1729: el Figma lo define sin token. Igual en los dos modos.
const TOAST_BACKGROUND = '#0F1729';
// Sombra del Figma: 0, 8, desenfoque 24, negro al 25 % (#00000040). No hay token con esos valores.
const TOAST_SHADOW: BoxShadowValue[] = [
  { offsetX: 0, offsetY: 8, blurRadius: 24, spreadDistance: 0, color: '#00000040' },
];

export function Toast({ icon, message }: ToastProps) {
  const { colors, typography } = useTheme();

  const toastStyle: ViewStyle = {
    flexDirection: 'row',
    alignItems: 'center',
    gap: TOAST_GAP,
    paddingLeft: TOAST_PADDING_LEFT,
    paddingRight: TOAST_PADDING_RIGHT,
    paddingVertical: TOAST_PADDING_VERTICAL,
    borderRadius: TOAST_RADIUS,
    backgroundColor: TOAST_BACKGROUND,
    boxShadow: TOAST_SHADOW,
  };

  // accessibilityLiveRegion: Android anuncia el aviso al aparecer.
  return (
    <View style={toastStyle} accessible accessibilityLiveRegion="polite">
      {/* El ícono es decorativo: el texto lleva el mensaje. */}
      <Icon name={icon} size={ICON_SIZE} color={colors.text.onBrand} />
      {/* Texto del Figma: 15 semibold; no hay token exacto (bodyMedium es 15 regular),
          así que se usa bodyMedium con la fuente Inter semibold del tema. */}
      <Text
        numberOfLines={2}
        style={[typography.bodyMedium, { fontFamily: fontFamily.interSemiBold, color: colors.text.onBrand, flexShrink: 1 }]}
      >
        {message}
      </Text>
    </View>
  );
}
