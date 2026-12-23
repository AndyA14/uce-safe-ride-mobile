// Organismo CashCodeCard del Figma: código que el pasajero muestra al subir para pagar en efectivo.
// Colores, texto y radio salen del tema. Sin sombra en el Figma.
import { Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';

import { getCashCodeCardLabel } from './organismLabels';

export type CashCodeCardProps = {
  /** Por ejemplo "UCE-4821". */
  code: string;
  /** Por defecto "Muestra este código al subir". */
  title?: string;
  /** Por defecto "El conductor confirma tu pago desde su app". */
  hint?: string;
};

// Textos del Figma, usados por defecto.
const DEFAULT_TITLE = 'Muestra este código al subir';
const DEFAULT_HINT = 'El conductor confirma tu pago desde su app';

// Medidas del Figma. Las que coinciden con un token lo usan.
const CARD_GAP = spacing.sm; // 8
const CARD_PADDING = 20; // no hay token para 20
const CARD_BORDER_WIDTH = 1;

export function CashCodeCard({ code, title = DEFAULT_TITLE, hint = DEFAULT_HINT }: CashCodeCardProps) {
  const { colors, typography, radius } = useTheme();

  // Una sola capa: sin sombra, así que el recorte no corta nada.
  const cardStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    alignItems: 'center',
    gap: CARD_GAP,
    padding: CARD_PADDING,
    borderRadius: radius.lg, // 20
    borderWidth: CARD_BORDER_WIDTH,
    borderColor: colors.border.default,
    backgroundColor: colors.bg.surface,
    overflow: 'hidden',
  };

  return (
    <View style={cardStyle} accessible accessibilityLabel={getCashCodeCardLabel({ code, title, hint })}>
      <Text style={[typography.labelSmall, { color: colors.text.muted, textAlign: 'center' }]}>{title}</Text>
      <Text numberOfLines={1} style={[typography.displayLarge, { color: colors.text.primary, textAlign: 'center' }]}>
        {code}
      </Text>
      <Text style={[typography.caption, { color: colors.text.muted, textAlign: 'center' }]}>{hint}</Text>
    </View>
  );
}
