// Organismo ChatInput del Figma: campo de texto en una píldora con el botón de enviar a la derecha.
// Colores, texto, radio y sombra salen del tema.
import { TextInput, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { IconButton } from '@shared/ui/atoms';

export type ChatInputProps = {
  value: string;
  onChangeText: (text: string) => void;
  /** Se llama con el texto al tocar el botón o al presionar enviar en el teclado. */
  onSend: (text: string) => void;
  /** Por defecto "Escribe tu destino…". */
  placeholder?: string;
  /** Del campo de texto. Por defecto, el placeholder. */
  accessibilityLabel?: string;
  /** Del botón de enviar. Por defecto "Enviar". */
  sendAccessibilityLabel?: string;
};

// Textos del Figma, usados por defecto.
const DEFAULT_PLACEHOLDER = 'Escribe tu destino…';
const DEFAULT_SEND_ACCESSIBILITY_LABEL = 'Enviar';

// Medidas del Figma. Las que coinciden con un token lo usan.
const INPUT_HEIGHT = 60;
const INPUT_GAP = 10; // no hay token para 10
const INPUT_PADDING_LEFT = 18; // no hay token para 18
const INPUT_PADDING_RIGHT = spacing.sm; // 8
const INPUT_BORDER_WIDTH = 1;

export function ChatInput({
  value,
  onChangeText,
  onSend,
  placeholder = DEFAULT_PLACEHOLDER,
  accessibilityLabel,
  sendAccessibilityLabel = DEFAULT_SEND_ACCESSIBILITY_LABEL,
}: ChatInputProps) {
  const { colors, typography, radius, elevation } = useTheme();

  // Decisión (no está en el Figma): con el texto vacío o solo espacios no se envía. No cambia nada visual.
  const send = () => {
    if (value.trim()) onSend(value);
  };

  const containerStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    flexDirection: 'row',
    alignItems: 'center',
    gap: INPUT_GAP,
    height: INPUT_HEIGHT,
    paddingLeft: INPUT_PADDING_LEFT,
    paddingRight: INPUT_PADDING_RIGHT,
    borderRadius: radius.xl, // 28
    borderWidth: INPUT_BORDER_WIDTH,
    borderColor: colors.border.divider,
    backgroundColor: colors.bg.surface,
    // Sombra del Figma: 0, 8, desenfoque 32, #0033A0 al 10 % (= elevation2).
    ...elevation.elevation2,
  };

  return (
    <View style={containerStyle}>
      {/* Ocupa el espacio que queda: con un texto largo se desplaza dentro del campo y el botón no se mueve.
          Sin borde, fondo ni relleno propios (Android le pone relleno y una línea por defecto). */}
      <TextInput
        value={value}
        onChangeText={onChangeText}
        placeholder={placeholder}
        placeholderTextColor={colors.text.muted}
        accessibilityLabel={accessibilityLabel ?? placeholder}
        returnKeyType="send"
        onSubmitEditing={send}
        multiline={false}
        underlineColorAndroid="transparent"
        style={[typography.bodyLarge, { flex: 1, padding: 0, color: colors.text.primary }]}
      />
      <IconButton icon="navigation" variant="primary" onPress={send} accessibilityLabel={sendAccessibilityLabel} />
    </View>
  );
}
