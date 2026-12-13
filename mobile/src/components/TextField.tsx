/** Molécula de campo de texto: etiqueta visible, campo y mensaje de error accesible. */
import { useState } from 'react';
import { StyleSheet, TextInput, View, type TextInputProps } from 'react-native';

import { useTheme } from '@/theme';

import { AppText } from './AppText';

/** Propiedades del campo (además de las de TextInput). */
interface TextFieldProps extends TextInputProps {
  /** Etiqueta que se muestra encima del campo y que lee el lector de pantalla. */
  label: string;
  /** Mensaje de error debajo del campo (texto, no solo color). */
  error?: string | null;
}

export function TextField({ label, error, style, onFocus, onBlur, ...props }: TextFieldProps) {
  const theme = useTheme();
  // Si el campo está seleccionado, el borde cambia al color de foco.
  const [focused, setFocused] = useState(false);
  const borderColor = error ? theme.colors.status.danger : focused ? theme.colors.border.focus : theme.colors.border.default;

  return (
    <View style={{ gap: theme.space.xs }}>
      <AppText variant="Label/Small">{label}</AppText>
      <TextInput
        {...props}
        accessibilityLabel={label}
        accessibilityHint={error ?? undefined}
        placeholderTextColor={theme.colors.text.secondary}
        onFocus={(event) => {
          setFocused(true);
          onFocus?.(event);
        }}
        onBlur={(event) => {
          setFocused(false);
          onBlur?.(event);
        }}
        style={[
          theme.typography['Body/Medium'],
          styles.input,
          {
            minHeight: theme.touchTarget,
            paddingHorizontal: theme.space.md,
            borderRadius: theme.radius.md,
            borderColor,
            backgroundColor: theme.colors.bg.subtle,
            color: theme.colors.text.primary,
          },
          style,
        ]}
      />
      {error ? (
        <AppText variant="Caption" tone="danger" accessibilityLiveRegion="polite">
          {error}
        </AppText>
      ) : null}
    </View>
  );
}

// Grosor del borde del campo (el color sale del tema).
const styles = StyleSheet.create({ input: { borderWidth: 1 } });
