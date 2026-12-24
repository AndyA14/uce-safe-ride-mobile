// Molécula ActionMenu del Figma (frame Overlay/Menú de ruta): menú de opciones con ícono y texto.
// Las opciones van juntas, sin fondo ni separadores. Fondo bg.surface (blanco en claro).
import { Pressable, Text, View, type ViewStyle } from 'react-native';

import { radius, spacing, useTheme } from '@shared/theme';
import { Icon, type IconName } from '@shared/ui/atoms';

export type ActionMenuOption = {
  icon: IconName;
  label: string;
  onPress: () => void;
};

export type ActionMenuProps = {
  options: ActionMenuOption[];
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const MENU_PADDING = 6; // no hay token para 6
const OPTION_HEIGHT = 52;
const OPTION_PADDING_HORIZONTAL = spacing.md; // 12
const OPTION_GAP = spacing.md; // 12
const ICON_SIZE = 20;
const ICON_STROKE_WIDTH = 2;
// No está en el Figma: misma respuesta al toque que los demás componentes.
const PRESSED_OPACITY = 0.85;

export function ActionMenu({ options }: ActionMenuProps) {
  const { colors, typography } = useTheme();

  const menuStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 345, pero no se fija.
    alignSelf: 'stretch',
    padding: MENU_PADDING,
    borderRadius: radius.lg, // 20
    // El Figma solo define el modo claro (blanco); bg.surface se adapta al oscuro.
    backgroundColor: colors.bg.surface,
  };

  return (
    <View accessibilityRole="menu" style={menuStyle}>
      {options.map((option) => (
        <Pressable
          key={option.label}
          onPress={option.onPress}
          accessibilityRole="menuitem"
          accessibilityLabel={option.label}
          style={({ pressed }) => [
            {
              height: OPTION_HEIGHT,
              flexDirection: 'row',
              alignItems: 'center',
              gap: OPTION_GAP,
              paddingHorizontal: OPTION_PADDING_HORIZONTAL,
              borderRadius: radius.md, // 14
            },
            pressed && { opacity: PRESSED_OPACITY },
          ]}
        >
          {/* El ícono es decorativo: el texto lleva la acción. */}
          <Icon name={option.icon} size={ICON_SIZE} strokeWidth={ICON_STROKE_WIDTH} color={colors.text.primary} />
          {/* Texto del Figma: 16 regular (= bodyLarge). */}
          <Text numberOfLines={1} style={[typography.bodyLarge, { flex: 1, color: colors.text.primary }]}>
            {option.label}
          </Text>
        </Pressable>
      ))}
    </View>
  );
}
