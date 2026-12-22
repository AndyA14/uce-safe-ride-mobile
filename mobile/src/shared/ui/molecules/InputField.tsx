// Molécula InputField del Figma: etiqueta, campo con ícono opcional y texto de ayuda o error.
import { useState } from 'react';
import { Text, TextInput, View, type TextInputProps, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Icon, type IconName } from '@shared/ui/atoms';

export type InputFieldProps = Omit<TextInputProps, 'style' | 'accessibilityLabel'> & {
  label: string;
  /** Ícono a la izquierda del texto. */
  icon?: IconName;
  /** Texto de ayuda debajo del campo. Se oculta si hay error. */
  helperText?: string;
  /** Mensaje de error. Si se pasa, el campo se muestra en estado de error (gana sobre el foco). */
  error?: string;
};

// Medidas del Figma. Las que coinciden con un token de espacio lo usan.
const FIELD_GAP = spacing.sm; // 8: entre etiqueta, campo y ayuda
const FIELD_HEIGHT = 56;
const FIELD_PADDING_HORIZONTAL = spacing.lg; // 16
const FIELD_CONTENT_GAP = spacing.md; // 12: entre ícono y texto
const FIELD_BORDER_WIDTH = 2;
const FOCUS_HALO_SPREAD = 4;
const ICON_SIZE = 20;
const HELPER_HEIGHT = 16;
const HELPER_GAP = 6;
const HELPER_ICON_SIZE = 14;
const TRANSPARENT = 'transparent';

export function InputField({ label, icon, helperText, error, onFocus, onBlur, ...inputProps }: InputFieldProps) {
  const { colors, typography, radius } = useTheme();
  const [focused, setFocused] = useState(false);

  const hasError = Boolean(error);
  // Si hay error y foco a la vez, gana el error.
  const isFocused = focused && !hasError;

  const iconColor = hasError ? colors.status.danger : isFocused ? colors.brand.primary : colors.text.muted;

  const fieldStyle: ViewStyle = {
    flexDirection: 'row',
    alignItems: 'center',
    gap: FIELD_CONTENT_GAP,
    height: FIELD_HEIGHT,
    paddingHorizontal: FIELD_PADDING_HORIZONTAL,
    borderRadius: radius.lg,
    // El borde existe siempre para que el campo no cambie de tamaño al enfocar.
    borderWidth: FIELD_BORDER_WIDTH,
    borderColor: hasError ? colors.status.danger : isFocused ? colors.brand.primary : TRANSPARENT,
    backgroundColor: isFocused ? colors.bg.surface : colors.bg.surfaceAlt,
    // Halo de foco: en el Figma es azul fijo al 15 %; aquí se usa el token brand.primary18
    // para que también se vea en modo oscuro.
    ...(isFocused && { boxShadow: `0 0 0 ${FOCUS_HALO_SPREAD}px ${colors.brand.primary18}` }),
  };

  return (
    <View style={{ alignSelf: 'stretch', gap: FIELD_GAP }}>
      <Text style={[typography.labelMedium, { color: colors.text.primary }]}>{label}</Text>

      <View style={fieldStyle}>
        {icon && <Icon name={icon} size={ICON_SIZE} color={iconColor} />}
        <TextInput
          {...inputProps}
          accessibilityLabel={label}
          placeholderTextColor={colors.text.muted}
          style={[typography.bodyLarge, { flex: 1, color: colors.text.primary }]}
          onFocus={(event) => {
            setFocused(true);
            onFocus?.(event);
          }}
          onBlur={(event) => {
            setFocused(false);
            onBlur?.(event);
          }}
        />
      </View>

      {/* Ayuda: el error reemplaza al texto de ayuda normal. */}
      {hasError ? (
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: HELPER_GAP, height: HELPER_HEIGHT }}>
          <Icon name="triangle-alert" size={HELPER_ICON_SIZE} color={colors.status.danger} />
          <Text style={[typography.caption, { color: colors.status.danger }]}>{error}</Text>
        </View>
      ) : helperText ? (
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: HELPER_GAP, height: HELPER_HEIGHT }}>
          <Text style={[typography.caption, { color: colors.text.muted }]}>{helperText}</Text>
        </View>
      ) : null}
    </View>
  );
}
