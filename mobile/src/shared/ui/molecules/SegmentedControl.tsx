// Molécula SegmentedControl del Figma: selector de 2 o más opciones en partes iguales.
import { Pressable, Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';

export type SegmentedControlOption<T extends string = string> = {
  value: T;
  label: string;
};

export type SegmentedControlProps<T extends string = string> = {
  /** En el Figma hay 2; acepta 2 o más con el mismo reparto. */
  options: SegmentedControlOption<T>[];
  value: T;
  onChange: (value: T) => void;
  /** No está en el Figma: cuánto puede crecer el texto con la letra grande del sistema. Por defecto, sin tope. */
  maxFontSizeMultiplier?: number;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CONTROL_HEIGHT = 48;
const CONTROL_PADDING = spacing.xs; // 4
const CONTROL_GAP = spacing.xs; // 4
const SEGMENT_RADIUS = 10; // no hay token para 10
const PRESSED_OPACITY = 0.85;

export function SegmentedControl<T extends string = string>({
  options,
  value,
  onChange,
  maxFontSizeMultiplier,
}: SegmentedControlProps<T>) {
  const { colors, typography, radius, elevation } = useTheme();

  return (
    <View
      accessibilityRole="tablist"
      style={{
        alignSelf: 'stretch',
        flexDirection: 'row',
        gap: CONTROL_GAP,
        height: CONTROL_HEIGHT,
        padding: CONTROL_PADDING,
        borderRadius: radius.md,
        backgroundColor: colors.bg.surfaceAlt,
      }}
    >
      {options.map((option) => {
        const selected = option.value === value;
        return (
          <Pressable
            key={option.value}
            onPress={() => onChange(option.value)}
            accessibilityRole="tab"
            accessibilityState={{ selected }}
            accessibilityLabel={option.label}
            style={({ pressed }) => [
              {
                // Partes iguales y todo el alto disponible.
                flex: 1,
                alignItems: 'center',
                justifyContent: 'center',
                borderRadius: SEGMENT_RADIUS,
              },
              selected && { backgroundColor: colors.bg.surface, ...elevation.elevation1 },
              !selected && pressed && { opacity: PRESSED_OPACITY },
            ]}
          >
            <Text
              maxFontSizeMultiplier={maxFontSizeMultiplier}
              style={[typography.labelMedium, { color: selected ? colors.text.primary : colors.text.muted }]}
            >
              {option.label}
            </Text>
          </Pressable>
        );
      })}
    </View>
  );
}
