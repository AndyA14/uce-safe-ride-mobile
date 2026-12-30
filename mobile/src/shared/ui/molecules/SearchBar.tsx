// Molécula SearchBar del Figma: barra de búsqueda con ícono, campo de texto y burbuja de filtros opcional.
import { Pressable, Text, TextInput, View, type TextInputProps, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Icon } from '@shared/ui/atoms';

export type SearchBarProps = Omit<TextInputProps, 'style' | 'onPress'> & {
  /**
   * No está en el Figma como variante: si se pasa, la barra es un botón y no se escribe en ella.
   * Sirve para abrir otra pantalla, que es la que busca.
   */
  onPress?: () => void;
  /** Si se pasa, se dibuja la burbuja de filtros a la derecha. */
  onFilterPress?: () => void;
  /** Por defecto "Filtros". */
  filterAccessibilityLabel?: string;
};

// Medidas del Figma. Las que coinciden con un token de espacio lo usan.
const BAR_HEIGHT = 56;
const BAR_GAP = spacing.md; // 12: entre ícono, campo y burbuja
const BAR_PADDING_LEFT = 18;
// Con burbuja, el padding derecho es 6 para que la burbuja de 44 quede centrada en el alto de 56.
const BAR_PADDING_RIGHT_WITH_FILTER = 6;
const BAR_PADDING_RIGHT_WITHOUT_FILTER = BAR_PADDING_LEFT;
const SEARCH_ICON_SIZE = 20;
const FILTER_SIZE = 44;
const FILTER_ICON_SIZE = 18;
const PRESSED_OPACITY = 0.85;
const DEFAULT_FILTER_ACCESSIBILITY_LABEL = 'Filtros';

export function SearchBar({
  onPress,
  onFilterPress,
  filterAccessibilityLabel = DEFAULT_FILTER_ACCESSIBILITY_LABEL,
  placeholder,
  accessibilityLabel,
  returnKeyType = 'search',
  // Un buscador no cambia lo que se escribe: sin mayúscula inicial ni corrección. Se puede sobrescribir.
  autoCapitalize = 'none',
  autoCorrect = false,
  spellCheck = false,
  ...inputProps
}: SearchBarProps) {
  const { colors, typography, radius, elevation } = useTheme();
  // Decisión: sin onFilterPress no se dibuja la burbuja y el padding derecho pasa a 18.
  const showFilter = Boolean(onFilterPress);

  const barStyle: ViewStyle = {
    alignSelf: 'stretch',
    flexDirection: 'row',
    alignItems: 'center',
    gap: BAR_GAP,
    height: BAR_HEIGHT,
    paddingLeft: BAR_PADDING_LEFT,
    paddingRight: showFilter ? BAR_PADDING_RIGHT_WITH_FILTER : BAR_PADDING_RIGHT_WITHOUT_FILTER,
    borderRadius: radius.lg,
    backgroundColor: colors.bg.surface,
    ...elevation.elevation2,
  };

  const searchIcon = <Icon name="search" size={SEARCH_ICON_SIZE} color={colors.brand.primary} />;

  return (
    <View style={barStyle}>
      {onPress ? (
        <Pressable
          onPress={onPress}
          accessibilityRole="button"
          accessibilityLabel={accessibilityLabel ?? placeholder}
          style={({ pressed }) => [
            { flex: 1, alignSelf: 'stretch', flexDirection: 'row', alignItems: 'center', gap: BAR_GAP },
            pressed && { opacity: PRESSED_OPACITY },
          ]}
        >
          {searchIcon}
          <Text numberOfLines={1} style={[typography.bodyLarge, { flex: 1, color: colors.text.muted }]}>
            {placeholder}
          </Text>
        </Pressable>
      ) : (
        <>
          {searchIcon}
          <TextInput
            {...inputProps}
            placeholder={placeholder}
            // Si no se pasa una etiqueta, el lector de pantalla usa el placeholder.
            accessibilityLabel={accessibilityLabel ?? placeholder}
            returnKeyType={returnKeyType}
            autoCapitalize={autoCapitalize}
            autoCorrect={autoCorrect}
            spellCheck={spellCheck}
            placeholderTextColor={colors.text.muted}
            style={[typography.bodyLarge, { flex: 1, color: colors.text.primary }]}
          />
        </>
      )}
      {showFilter && (
        <Pressable
          onPress={onFilterPress}
          accessibilityRole="button"
          accessibilityLabel={filterAccessibilityLabel}
          style={({ pressed }) => [
            {
              width: FILTER_SIZE,
              height: FILTER_SIZE,
              borderRadius: radius.md,
              backgroundColor: colors.brand.soft,
              alignItems: 'center',
              justifyContent: 'center',
            },
            pressed && { opacity: PRESSED_OPACITY },
          ]}
        >
          <Icon name="sliders-horizontal" size={FILTER_ICON_SIZE} color={colors.brand.primary} />
        </Pressable>
      )}
    </View>
  );
}
