// Molécula StatTile del Figma: tarjeta con burbuja de ícono, un valor numérico y su etiqueta, 4 tonos.
import { Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme, type ColorTokens } from '@shared/theme';
import { Icon, type IconName } from '@shared/ui/atoms';

export type StatTileTone = 'info' | 'success' | 'warning' | 'danger';

export type StatTileProps = {
  tone: StatTileTone;
  icon: IconName;
  value: string | number;
  label: string;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const TILE_PADDING = spacing.lg; // 16
const TILE_GAP = 10;
const TILE_BORDER_WIDTH = 1;
const ICON_BUBBLE_SIZE = 36;
const ICON_SIZE = 18;
// Overline tiene interlineado 12 con letra 13: en Android recorta los trazos bajos ("j" de "Viajes").
// Se agranda el área del texto con padding y se devuelve con margen negativo: no cambia el diseño.
const OVERLINE_CLIP_FIX = 4;

type ToneStyle = { icon: string; bubble: string };

// Color del ícono y fondo de la burbuja de cada tono.
// Decisión: en el Figma algunos trazos del ícono salen en text.primary en los tonos warning, success
// e info; parece un descuido de la maqueta, así que se usa un solo color por tono.
function getToneStyle(tone: StatTileTone, colors: ColorTokens): ToneStyle {
  switch (tone) {
    case 'info':
      return { icon: colors.status.info, bubble: colors.status.infoSoft };
    case 'success':
      return { icon: colors.status.success, bubble: colors.status.successSoft };
    case 'warning':
      return { icon: colors.status.warningStrong, bubble: colors.accent.soft };
    case 'danger':
      return { icon: colors.status.danger, bubble: colors.status.dangerSoft };
  }
}

export function StatTile({ tone, icon, value, label }: StatTileProps) {
  const { colors, typography, radius, elevation } = useTheme();
  const toneStyle = getToneStyle(tone, colors);

  // Sin ancho fijo: lo define quien la use (por ejemplo, dos por fila).
  const tileStyle: ViewStyle = {
    alignItems: 'flex-start',
    gap: TILE_GAP,
    padding: TILE_PADDING,
    borderRadius: radius.xl,
    borderWidth: TILE_BORDER_WIDTH,
    borderColor: colors.border.divider,
    backgroundColor: colors.bg.surface,
    ...elevation.elevation1,
  };

  return (
    <View style={tileStyle}>
      <View
        style={{
          width: ICON_BUBBLE_SIZE,
          height: ICON_BUBBLE_SIZE,
          borderRadius: radius.sm,
          backgroundColor: toneStyle.bubble,
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <Icon name={icon} size={ICON_SIZE} color={toneStyle.icon} />
      </View>
      <Text style={[typography.numericStat, { color: colors.text.primary }]}>{value}</Text>
      <Text
        style={[
          typography.overline,
          { color: colors.text.muted, paddingBottom: OVERLINE_CLIP_FIX, marginBottom: -OVERLINE_CLIP_FIX },
        ]}
      >
        {label}
      </Text>
    </View>
  );
}
