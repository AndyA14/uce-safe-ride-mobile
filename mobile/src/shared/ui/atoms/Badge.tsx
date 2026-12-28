// Átomo Badge del Figma: píldora con un punto y un texto, 6 tonos. Colores, texto y radio salen del tema.
import { Text, View, type ViewStyle } from 'react-native';

import { useTheme, type ColorTokens } from '@shared/theme';

export type BadgeTone = 'success' | 'warning' | 'danger' | 'info' | 'neutral' | 'on-dark';

export type BadgeProps = {
  label: string;
  /** Por defecto 'neutral'. */
  tone?: BadgeTone;
  /** No está en el Figma: cuánto puede crecer el texto con la letra grande del sistema. Por defecto, sin tope. */
  maxFontSizeMultiplier?: number;
};

// Valores del Figma que no tienen token en el tema.
const PADDING_VERTICAL = 5;
const PADDING_RIGHT = 12;
const PADDING_LEFT = 10;
const DOT_GAP = 6;
const DOT_SIZE = 8;
const BORDER_WIDTH = 1;

type ToneStyle = { background: string; dot: string; text: string; border?: string };

// Relleno, color del punto, color del texto y borde de cada tono.
function getToneStyle(tone: BadgeTone, colors: ColorTokens): ToneStyle {
  switch (tone) {
    case 'success':
      return { background: colors.status.successSoft, dot: colors.status.success, text: colors.status.successStrong };
    case 'warning':
      return { background: colors.status.warningSoft, dot: colors.status.warning, text: colors.status.warningStrong };
    case 'danger':
      return { background: colors.status.dangerSoft, dot: colors.status.danger, text: colors.status.dangerStrong };
    case 'info':
      return { background: colors.status.infoSoft, dot: colors.status.info, text: colors.status.infoStrong };
    case 'neutral':
      return { background: colors.bg.surfaceAlt, dot: colors.text.muted, text: colors.text.muted };
    case 'on-dark':
      return {
        background: colors.bg.onBrand1,
        dot: colors.status.success,
        text: colors.text.onBrand,
        border: colors.bg.onBrand2,
      };
  }
}

export function Badge({ label, tone = 'neutral', maxFontSizeMultiplier }: BadgeProps) {
  const { colors, typography, radius } = useTheme();
  const toneStyle = getToneStyle(tone, colors);

  const containerStyle: ViewStyle = {
    // Se ajusta a su contenido: punto y texto en fila, centrados verticalmente.
    alignSelf: 'flex-start',
    flexDirection: 'row',
    alignItems: 'center',
    gap: DOT_GAP,
    paddingTop: PADDING_VERTICAL,
    paddingBottom: PADDING_VERTICAL,
    paddingRight: PADDING_RIGHT,
    paddingLeft: PADDING_LEFT,
    borderRadius: radius.full,
    backgroundColor: toneStyle.background,
    ...(toneStyle.border && { borderWidth: BORDER_WIDTH, borderColor: toneStyle.border }),
  };

  return (
    <View style={containerStyle} accessible accessibilityRole="text" accessibilityLabel={label}>
      {/* Punto decorativo: oculto para el lector de pantalla. */}
      <View
        accessibilityElementsHidden
        importantForAccessibility="no-hide-descendants"
        style={{ width: DOT_SIZE, height: DOT_SIZE, borderRadius: radius.full, backgroundColor: toneStyle.dot }}
      />
      {/* Overline: se respeta el interlineado del token (12, menor que la letra). */}
      <Text maxFontSizeMultiplier={maxFontSizeMultiplier} style={[typography.overline, { color: toneStyle.text }]}>
        {label}
      </Text>
    </View>
  );
}
