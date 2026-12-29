// Título de la pantalla de Rutas, en sus dos vistas: línea pequeña, título y, si llega, un botón a la derecha.
import type { ReactNode } from 'react';
import { Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';

type RoutesHeaderProps = {
  overline: string;
  title: string;
  action?: ReactNode;
};

// Medidas del Figma.
const ACTION_GAP = 10; // no hay token para 10
const TEXTS_GAP = spacing.xs; // 4
// No está en el Figma: con la letra grande del sistema el título crece hasta aquí y, si no cabe, se encoge
// antes de cortarse. Los mismos valores de Inicio.
const MAX_FONT_SCALE = 1.2;
const TITLE_MIN_SHRINK = 0.8;

export function RoutesHeader({ overline, title, action }: RoutesHeaderProps) {
  const { colors, typography } = useTheme();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: ACTION_GAP }}>
      <View style={{ flex: 1, gap: TEXTS_GAP }}>
        <Text maxFontSizeMultiplier={MAX_FONT_SCALE} style={[typography.overline, { color: colors.text.muted }]}>
          {overline}
        </Text>
        <Text
          accessibilityRole="header"
          numberOfLines={1}
          adjustsFontSizeToFit
          minimumFontScale={TITLE_MIN_SHRINK}
          maxFontSizeMultiplier={MAX_FONT_SCALE}
          style={[typography.displayLarge, { color: colors.text.primary }]}
        >
          {title}
        </Text>
      </View>
      {action}
    </View>
  );
}
