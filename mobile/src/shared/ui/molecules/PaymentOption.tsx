// Molécula PaymentOption del Figma: tarjeta tocable para elegir un medio de pago, con indicador de selección.
import { Pressable, Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Icon, type IconName } from '@shared/ui/atoms';

export type PaymentOptionProps = {
  title: string;
  description?: string;
  icon: IconName;
  selected: boolean;
  onPress: () => void;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CARD_MIN_HEIGHT = 68;
const CARD_GAP = spacing.md; // 12
const CARD_RADIUS = 18; // no hay token para 18
const CARD_PADDING_VERTICAL = 14;
const CARD_PADDING_HORIZONTAL = spacing.lg; // 16
const CARD_BORDER = 1;
const CARD_BORDER_SELECTED = 2;
const ICON_SIZE = 24;
const TEXT_GAP = spacing['2xs']; // 2
const INDICATOR_SIZE = 22;
const INDICATOR_BORDER = 2;
// Con borde de 6 en un círculo de 22 queda un círculo interior de 10.
const INDICATOR_BORDER_SELECTED = 6;
const PRESSED_OPACITY = 0.85;

export function PaymentOption({ title, description, icon, selected, onPress }: PaymentOptionProps) {
  const { colors, typography, radius } = useTheme();
  const borderWidth = selected ? CARD_BORDER_SELECTED : CARD_BORDER;

  const cardStyle: ViewStyle = {
    alignSelf: 'stretch',
    flexDirection: 'row',
    alignItems: 'center',
    gap: CARD_GAP,
    minHeight: CARD_MIN_HEIGHT,
    borderRadius: CARD_RADIUS,
    borderWidth,
    borderColor: selected ? colors.brand.primary : colors.border.default,
    backgroundColor: selected ? colors.brand.soft : colors.bg.surface,
    // En el Figma el borde va por dentro y el padding se mide desde el borde exterior; en React Native
    // el borde ocupa espacio dentro de la caja. Se resta el borde actual para que se vea igual y el
    // contenido no se mueva al cambiar de estado (normal: 13 y 15; seleccionado: 12 y 14).
    paddingVertical: CARD_PADDING_VERTICAL - borderWidth,
    paddingHorizontal: CARD_PADDING_HORIZONTAL - borderWidth,
  };

  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="radio"
      accessibilityState={{ selected, checked: selected }}
      accessibilityLabel={[title, description].filter(Boolean).join(', ')}
      style={({ pressed }) => [cardStyle, pressed && { opacity: PRESSED_OPACITY }]}
    >
      <Icon name={icon} size={ICON_SIZE} color={colors.text.primary} />

      <View style={{ flex: 1, gap: TEXT_GAP }}>
        <Text style={[typography.labelMedium, { color: colors.text.primary }]}>{title}</Text>
        {description && <Text style={[typography.caption, { color: colors.text.muted }]}>{description}</Text>}
      </View>

      {/* Indicador de selección (radio). */}
      <View
        style={{
          width: INDICATOR_SIZE,
          height: INDICATOR_SIZE,
          borderRadius: radius.full,
          borderWidth: selected ? INDICATOR_BORDER_SELECTED : INDICATOR_BORDER,
          borderColor: selected ? colors.brand.primary : colors.border.default,
          ...(selected && { backgroundColor: colors.bg.surface }),
        }}
      />
    </Pressable>
  );
}
