// Organismo BottomNav del Figma: barra inferior con 4 pestañas según el rol (variantes Rol × Activo 1..4).
// La pestaña activa muestra ícono y texto sobre el color de marca; las demás, solo el ícono.
// La posición y los márgenes en pantalla los pone la plantilla, no este componente.
import { Pressable, Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Icon } from '@shared/ui/atoms';

import { getBottomNavTabs, type BottomNavRole, type BottomNavTabNumber } from './bottomNavTabs';

export type BottomNavProps = {
  role: BottomNavRole;
  /** Pestaña activa, igual que "Activo" del Figma (1 a 4). */
  activeTab: BottomNavTabNumber;
  onTabPress: (tab: BottomNavTabNumber) => void;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const BAR_HEIGHT = 68;
const BAR_PADDING_HORIZONTAL = spacing.sm; // 8
const BAR_BORDER_WIDTH = 1;
const ACTIVE_TAB_WIDTH = 118;
// También es el área táctil mínima de cada pestaña.
const TAB_SIZE = 52;
const TAB_RADIUS = 18; // no hay token para 18
const TAB_GAP = spacing.sm; // 8
const ICON_SIZE = 22;
// No está en el Figma: misma respuesta al toque que SegmentedControl.
const PRESSED_OPACITY = 0.85;

export function BottomNav({ role, activeTab, onTabPress }: BottomNavProps) {
  const { colors, typography, radius, elevation } = useTheme();
  const tabs = getBottomNavTabs(role);

  const barStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    height: BAR_HEIGHT,
    paddingHorizontal: BAR_PADDING_HORIZONTAL,
    borderRadius: radius.xl, // 28
    borderWidth: BAR_BORDER_WIDTH,
    borderColor: colors.border.divider,
    backgroundColor: colors.bg.surface,
    // Sombra: el prototipo aprobado usa elevation2 (0, 8, desenfoque 32, #0033A0 al 10 %) en todas
    // las pantallas; la librería del Figma define elevation3 y se siguió el prototipo.
    ...elevation.elevation2,
  };

  return (
    <View accessibilityRole="tablist" style={barStyle}>
      {tabs.map((tab, index) => {
        const tabNumber = (index + 1) as BottomNavTabNumber;
        const selected = tabNumber === activeTab;
        const color = selected ? colors.brand.onPrimary : colors.text.muted;

        return (
          <Pressable
            key={tab.label}
            onPress={() => onTabPress(tabNumber)}
            accessibilityRole="tab"
            accessibilityState={{ selected }}
            accessibilityLabel={tab.label}
            style={({ pressed }) => [
              {
                height: TAB_SIZE,
                width: selected ? ACTIVE_TAB_WIDTH : TAB_SIZE,
                borderRadius: TAB_RADIUS,
                // Contenido en fila y centrado.
                flexDirection: 'row',
                alignItems: 'center',
                justifyContent: 'center',
                gap: TAB_GAP,
              },
              // Sombra del Figma: 0, 12, desenfoque 32, #0033A0 al 35 % (= glowPrimary).
              selected && { backgroundColor: colors.brand.primary, ...elevation.glowPrimary },
              !selected && pressed && { opacity: PRESSED_OPACITY },
            ]}
          >
            {/* El ícono es decorativo: la etiqueta la lleva la pestaña. */}
            <Icon name={tab.icon} size={ICON_SIZE} color={color} />
            {/* Las pestañas inactivas no muestran texto (solo lo anuncia el lector de pantalla). */}
            {selected && <Text style={[typography.labelMedium, { color }]}>{tab.label}</Text>}
          </Pressable>
        );
      })}
    </View>
  );
}
