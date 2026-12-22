// Molécula AlertCard del Figma: tarjeta de aviso con burbuja de ícono, título y descripción, 4 tonos.
import { Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme, type ColorTokens } from '@shared/theme';
import { Icon, type IconName } from '@shared/ui/atoms';

export type AlertCardTone = 'warning' | 'success' | 'danger' | 'info';

export type AlertCardProps = {
  tone: AlertCardTone;
  title: string;
  description?: string;
  /** Por defecto "triangle-alert", el que usa el Figma en los 4 tonos. */
  icon?: IconName;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CARD_PADDING = spacing.lg; // 16
const CARD_GAP = 14;
const ICON_BUBBLE_SIZE = 44;
const ICON_SIZE = 22;
const TEXT_GAP = spacing.xs; // 4
const DESCRIPTION_OPACITY = 0.85;

type ToneStyle = { background: string; foreground: string };

// Fondo de la tarjeta (status.<tono>Soft) y color del ícono y los textos (status.<tono>Strong).
function getToneStyle(tone: AlertCardTone, colors: ColorTokens): ToneStyle {
  switch (tone) {
    case 'warning':
      return { background: colors.status.warningSoft, foreground: colors.status.warningStrong };
    case 'success':
      return { background: colors.status.successSoft, foreground: colors.status.successStrong };
    case 'danger':
      return { background: colors.status.dangerSoft, foreground: colors.status.dangerStrong };
    case 'info':
      return { background: colors.status.infoSoft, foreground: colors.status.infoStrong };
  }
}

export function AlertCard({ tone, title, description, icon = 'triangle-alert' }: AlertCardProps) {
  const { colors, typography, radius } = useTheme();
  const toneStyle = getToneStyle(tone, colors);

  const cardStyle: ViewStyle = {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: CARD_GAP,
    padding: CARD_PADDING,
    borderRadius: radius.xl,
    backgroundColor: toneStyle.background,
  };

  // Solo el tono danger es una alerta. accessible agrupa la tarjeta para que el lector de pantalla
  // lea título y descripción juntos con el rol de alerta (sin él, iOS ignora el rol en un View).
  // Los demás tonos no llevan accessible ni rol.
  const isAlert = tone === 'danger';

  return (
    <View
      style={cardStyle}
      accessible={isAlert ? true : undefined}
      accessibilityRole={isAlert ? 'alert' : undefined}
    >
      <View
        style={{
          width: ICON_BUBBLE_SIZE,
          height: ICON_BUBBLE_SIZE,
          borderRadius: radius.md,
          backgroundColor: colors.bg.surface,
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <Icon name={icon} size={ICON_SIZE} color={toneStyle.foreground} />
      </View>
      <View style={{ flex: 1, gap: TEXT_GAP }}>
        <Text style={[typography.labelLarge, { color: toneStyle.foreground }]}>{title}</Text>
        {description && (
          <Text style={[typography.caption, { color: toneStyle.foreground, opacity: DESCRIPTION_OPACITY }]}>
            {description}
          </Text>
        )}
      </View>
    </View>
  );
}
