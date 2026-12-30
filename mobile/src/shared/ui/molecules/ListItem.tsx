// Molécula ListItem del Figma: fila con burbuja de ícono, título, descripción y elementos opcionales a la derecha.
import type { ReactNode } from 'react';
import { Pressable, Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Badge, Icon, Switch, type BadgeProps, type IconName } from '@shared/ui/atoms';

type ListItemBaseProps = {
  icon: IconName;
  title: string;
  description?: string;
  /** Insignia a la derecha (mismas props que el átomo Badge). */
  badge?: BadgeProps;
  /** Dónde va la insignia. Por defecto 'end', a la derecha; 'below', bajo el texto, para darle todo el ancho. */
  badgePlacement?: 'end' | 'below';
  /** Flecha a la derecha. Por defecto false. */
  showChevron?: boolean;
  /** Relleno arriba y abajo. Por defecto 10. */
  paddingVertical?: number;
  /** Relleno a los lados. Por defecto 14. */
  paddingHorizontal?: number;
};

// Fila que se puede tocar (o fila solo informativa): sin interruptor.
type ListItemPressableProps = ListItemBaseProps & {
  /** Si se pasa, toda la fila es un botón. */
  onPress?: () => void;
  /** Etiqueta del botón de la fila: solo aplica cuando hay onPress. Sin onPress, la fila es un View
   *  normal y el lector de pantalla lee el título y la descripción por separado. */
  accessibilityLabel?: string;
  switchValue?: never;
  onSwitchChange?: never;
};

// Fila con interruptor: no puede ser además un botón.
type ListItemSwitchProps = ListItemBaseProps & {
  /** Estado del interruptor. */
  switchValue?: boolean;
  /** El Switch se dibuja solo si se pasa esta prop. */
  onSwitchChange: (value: boolean) => void;
  onPress?: never;
  accessibilityLabel?: never;
};

// onPress y onSwitchChange no van juntos: una fila con interruptor ya tiene su control, y si toda
// la fila fuera un botón, el lector de pantalla la leería como un solo elemento y no llegaría al Switch.
export type ListItemProps = ListItemPressableProps | ListItemSwitchProps;

// Medidas del Figma. Las que coinciden con un token lo usan.
// Alto de 66: 10 + burbuja de 44 + 10, y el borde de 1 arriba y abajo. En Filtrar rutas el Figma usa 14 (74 de alto).
const ROW_PADDING_HORIZONTAL = 14;
const ROW_PADDING_VERTICAL = 10; // no hay token para 10
const ROW_GAP = 14;
const ROW_BORDER_WIDTH = 1;
const ICON_BUBBLE_SIZE = 44;
const ICON_SIZE = 22;
const TEXT_GAP = spacing['2xs']; // 2
const BADGE_BELOW_GAP = spacing.sm; // 8. No está en el Figma: entre el texto y la insignia de abajo.
const CHEVRON_SIZE = 20;
const PRESSED_OPACITY = 0.85;

export function ListItem({
  icon,
  title,
  description,
  badge,
  badgePlacement = 'end',
  switchValue = false,
  onSwitchChange,
  showChevron = false,
  paddingVertical = ROW_PADDING_VERTICAL,
  paddingHorizontal = ROW_PADDING_HORIZONTAL,
  onPress,
  accessibilityLabel,
}: ListItemProps) {
  const { colors, typography, radius } = useTheme();

  const rowStyle: ViewStyle = {
    alignSelf: 'stretch',
    flexDirection: 'row',
    alignItems: 'center',
    gap: ROW_GAP,
    paddingHorizontal,
    paddingVertical,
    borderRadius: radius.lg,
    borderWidth: ROW_BORDER_WIDTH,
    borderColor: colors.border.divider,
    backgroundColor: colors.bg.surface,
  };

  const content: ReactNode = (
    <>
      <View
        style={{
          width: ICON_BUBBLE_SIZE,
          height: ICON_BUBBLE_SIZE,
          borderRadius: radius.md,
          backgroundColor: colors.brand.soft,
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <Icon name={icon} size={ICON_SIZE} color={colors.brand.primary} />
      </View>

      <View style={{ flex: 1, gap: TEXT_GAP }}>
        <Text style={[typography.labelLarge, { color: colors.text.primary }]}>{title}</Text>
        {description && <Text style={[typography.caption, { color: colors.text.muted }]}>{description}</Text>}
        {badge && badgePlacement === 'below' && (
          <View style={{ marginTop: BADGE_BELOW_GAP - TEXT_GAP }}>
            <Badge {...badge} />
          </View>
        )}
      </View>

      {/* Decisión: en el Figma los tres elementos de la derecha aparecen a la vez, pero es un ejemplo
          con todo encendido. Aquí los tres son opcionales y solo se dibujan si se pasan. */}
      {badge && badgePlacement === 'end' && (
        // El View evita que el alignSelf: 'flex-start' del Badge lo pegue arriba dentro de la fila.
        <View>
          <Badge {...badge} />
        </View>
      )}
      {onSwitchChange && <Switch value={switchValue} onValueChange={onSwitchChange} accessibilityLabel={title} />}
      {showChevron && <Icon name="chevron-right" size={CHEVRON_SIZE} color={colors.text.muted} />}
    </>
  );

  if (onPress) {
    return (
      <Pressable
        onPress={onPress}
        accessibilityRole="button"
        accessibilityLabel={accessibilityLabel}
        style={({ pressed }) => [rowStyle, pressed && { opacity: PRESSED_OPACITY }]}
      >
        {content}
      </Pressable>
    );
  }

  return (
    <View style={rowStyle}>
      {content}
    </View>
  );
}
