// Título de la pantalla de inicio: el saludo y los botones de seguridad y notificaciones.
import { Text, View, type ViewStyle } from 'react-native';

import { spacing, useLayout, useTheme } from '@shared/theme';
import { IconButton } from '@shared/ui/atoms';

import { formatGreeting, getNotificationsLabel } from './studentHomeFormat';
import { useCurrentHour } from './useStudentHome';

type HomeHeaderProps = {
  firstName: string;
  hasNewNotifications: boolean;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const ROW_MIN_HEIGHT = 68; // dos líneas de displayLarge
// No está en el Figma: en horizontal el saludo cabe en una línea. Botón de 44 y 2 a cada lado, para que el scroll
// no corte el punto de notificaciones.
const ROW_MIN_HEIGHT_LANDSCAPE = 48;
const ROW_PADDING_HORIZONTAL = spacing.xl; // 24
const ROW_GAP = spacing.sm; // 8: entre el texto y los botones, y entre los botones
const DOT_SIZE = 12;
const DOT_BORDER_WIDTH = 2;
const DOT_OFFSET = -2; // sobresale 2 por encima del botón
// No está en el Figma: en pantallas de 360 o con letra grande el saludo se encoge un poco antes de cortarse.
const TITLE_MAX_FONT_SCALE = 1.2;
const TITLE_MIN_SHRINK = 0.8;

export function HomeHeader({ firstName, hasNewNotifications }: HomeHeaderProps) {
  const { colors, typography, radius } = useTheme();
  const { isLandscape } = useLayout();
  const hour = useCurrentHour();

  const rowStyle: ViewStyle = {
    flexDirection: 'row',
    alignItems: 'center',
    gap: ROW_GAP,
    minHeight: isLandscape ? ROW_MIN_HEIGHT_LANDSCAPE : ROW_MIN_HEIGHT,
    paddingHorizontal: ROW_PADDING_HORIZONTAL,
  };

  // Desviación: en el Figma el punto flota sobre la pantalla, aparte del botón. Aquí va sujeto a la esquina
  // superior derecha del botón, así lo sigue en cualquier ancho; sobresale 2, también hacia la derecha.
  const dotStyle: ViewStyle = {
    position: 'absolute',
    top: DOT_OFFSET,
    right: DOT_OFFSET,
    width: DOT_SIZE,
    height: DOT_SIZE,
    borderRadius: radius.full,
    borderWidth: DOT_BORDER_WIDTH,
    borderColor: colors.bg.app,
    // Rojo, como en el Figma, aunque en el resto de la app se reserva para las emergencias.
    backgroundColor: colors.status.danger,
  };

  return (
    <View style={rowStyle}>
      <Text
        accessibilityRole="header"
        numberOfLines={2}
        adjustsFontSizeToFit
        minimumFontScale={TITLE_MIN_SHRINK}
        maxFontSizeMultiplier={TITLE_MAX_FONT_SCALE}
        style={[typography.displayLarge, { flex: 1, color: colors.text.primary }]}
      >
        {formatGreeting(hour, firstName)}
      </Text>
      {/* Sin acción por ahora: las pantallas de seguridad y de notificaciones son de USR-91. */}
      <IconButton icon="shield-check" accessibilityLabel="Seguridad" />
      <View>
        <IconButton icon="bell" accessibilityLabel={getNotificationsLabel(hasNewNotifications)} />
        {hasNewNotifications ? <View pointerEvents="none" style={dotStyle} /> : null}
      </View>
    </View>
  );
}
