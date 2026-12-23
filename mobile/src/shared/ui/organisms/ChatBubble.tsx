// Organismo ChatBubble del Figma: mensaje del chat, de Kuntur (con su avatar, al inicio) o del usuario (al final).
// Colores, texto y sombra salen del tema.
import { Text, View, type ViewStyle } from 'react-native';

import { brand } from '@shared/config/brand';
import { useTheme } from '@shared/theme';
import { KunturAvatar } from '@shared/ui/atoms';

import { getChatBubbleLabel } from './organismLabels';

export type ChatAuthor = 'bot' | 'user';

export type ChatBubbleProps = {
  author: ChatAuthor;
  message: string;
};

// Medidas del Figma. No hay tokens para ellas.
const ROW_GAP = 8; // = spacing.sm, pero se deja junto a las otras medidas
const AVATAR_SIZE = 32;
const BUBBLE_PADDING_HORIZONTAL = 14;
const BUBBLE_PADDING_VERTICAL = 12;
const BUBBLE_GAP = 4;
const BUBBLE_RADIUS = 20;
// Esquina "de la cola": abajo a la izquierda en el bot y abajo a la derecha en el usuario.
const BUBBLE_TAIL_RADIUS = 6;
// Desviación: en el Figma la burbuja mide 250 de ancho fijo (de 342). Aquí es un máximo proporcional:
// se adapta al ancho del contenedor, se encoge si el texto es corto y crece en altura sin límite de líneas.
const BUBBLE_MAX_WIDTH_RATIO = 250 / 342;
const BUBBLE_MAX_WIDTH = `${BUBBLE_MAX_WIDTH_RATIO * 100}%` as const;

export function ChatBubble({ author, message }: ChatBubbleProps) {
  const { colors, typography, elevation } = useTheme();
  const isBot = author === 'bot';

  const bubbleStyle: ViewStyle = {
    maxWidth: BUBBLE_MAX_WIDTH,
    flexShrink: 1,
    gap: BUBBLE_GAP,
    paddingHorizontal: BUBBLE_PADDING_HORIZONTAL,
    paddingVertical: BUBBLE_PADDING_VERTICAL,
    borderTopLeftRadius: BUBBLE_RADIUS,
    borderTopRightRadius: BUBBLE_RADIUS,
    borderBottomRightRadius: isBot ? BUBBLE_RADIUS : BUBBLE_TAIL_RADIUS,
    borderBottomLeftRadius: isBot ? BUBBLE_TAIL_RADIUS : BUBBLE_RADIUS,
    backgroundColor: isBot ? colors.bg.surface : colors.brand.primary,
    // Sombra del Figma solo en el bot: 0, 1, desenfoque 2, #0F172A al 6 % (= elevation1).
    ...(isBot ? elevation.elevation1 : null),
  };

  return (
    // Un solo elemento accesible por burbuja: el avatar y el texto no se leen por separado.
    <View
      style={{
        alignSelf: 'stretch',
        flexDirection: 'row',
        alignItems: 'flex-end',
        justifyContent: isBot ? 'flex-start' : 'flex-end',
        gap: ROW_GAP,
      }}
      accessible
      accessibilityLabel={getChatBubbleLabel({ author, message, mascotName: brand.mascotName })}
    >
      {/* Kuntur neutral, decorativo (oculto para el lector). El ícono 'sparkles' del Figma está oculto: no se usa. */}
      {isBot ? <KunturAvatar state="neutral" size={AVATAR_SIZE} /> : null}
      <View style={bubbleStyle}>
        {/* Seleccionable para poder copiar el mensaje; no cambia el diseño. */}
        <Text
          selectable
          style={[
            typography.bodyMedium,
            { color: isBot ? colors.text.primary : colors.brand.onPrimary, textAlign: 'left' },
          ]}
        >
          {message}
        </Text>
      </View>
    </View>
  );
}
