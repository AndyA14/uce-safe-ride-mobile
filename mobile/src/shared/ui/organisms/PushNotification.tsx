// Organismo PushNotification del Figma: aviso de la app con su ícono, nombre, hora, título y texto.
// Colores, texto, radio y sombra salen del tema.
import { Pressable, Text, View, type ViewStyle } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';

import { brand } from '@shared/config/brand';
import { spacing, useTheme } from '@shared/theme';
import { Icon } from '@shared/ui/atoms';

import { getPushNotificationLabel } from './organismLabels';

export type PushNotificationProps = {
  /** Hasta 2 líneas. Puede traer emoji: es dato, el componente no lo agrega. */
  title: string;
  /** Hasta 3 líneas. */
  body: string;
  /** Por ejemplo "ahora". */
  timeLabel: string;
  /** No está en el Figma: si se pasa, el aviso se puede tocar. */
  onPress?: () => void;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CARD_GAP = spacing.md; // 12
const CARD_PADDING = 14; // no hay token para 14
const APP_ICON_SIZE = 40;
const APP_ICON_RADIUS = 10; // no hay token para 10
const APP_ICON_GLYPH_SIZE = 22;
// Degradado del ícono: de arriba a la izquierda a abajo a la derecha.
const APP_ICON_GRADIENT_START = { x: 0, y: 0 };
const APP_ICON_GRADIENT_END = { x: 1, y: 1 };
const TEXTS_GAP = spacing['2xs']; // 2
const HEADER_GAP = 6; // no hay token para 6
// Desviación: el Figma no limita las líneas; aquí el título se corta en 2 y el cuerpo en 3 para que un
// aviso largo no crezca sin fin.
const TITLE_MAX_LINES = 2;
const BODY_MAX_LINES = 3;
// En Android, overline (letra 13 con lineHeight 12) recorta por arriba la tilde de la Ñ de "Ñan".
// Se da espacio por arriba y se compensa con un margen negativo: el texto no se mueve y la altura total no cambia.
const OVERLINE_TOP_CLIP_FIX = 4;
// No está en el Figma: misma respuesta al toque que TripCard.
const PRESSED_OPACITY = 0.85;

export function PushNotification({ title, body, timeLabel, onPress }: PushNotificationProps) {
  const { colors, typography, radius, elevation } = useTheme();

  const cardStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 358, pero no se fija.
    alignSelf: 'stretch',
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: CARD_GAP,
    padding: CARD_PADDING,
    borderRadius: radius.xl, // 28
    backgroundColor: colors.bg.surface,
    // Sombra del Figma: 0, 12, desenfoque 48, #1F2687 al 22 % (= elevation3).
    ...elevation.elevation3,
  };

  const content = (
    <>
      <LinearGradient
        colors={[colors.brand.deep, colors.brand.primary]}
        start={APP_ICON_GRADIENT_START}
        end={APP_ICON_GRADIENT_END}
        style={{
          width: APP_ICON_SIZE,
          height: APP_ICON_SIZE,
          borderRadius: APP_ICON_RADIUS,
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <Icon name="bus-front" size={APP_ICON_GLYPH_SIZE} color={colors.status.warning} />
      </LinearGradient>

      {/* Ocupa el espacio que queda. */}
      <View style={{ flex: 1, gap: TEXTS_GAP }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: HEADER_GAP }}>
          <Text
            style={[
              typography.overline,
              { color: colors.text.muted, paddingTop: OVERLINE_TOP_CLIP_FIX, marginTop: -OVERLINE_TOP_CLIP_FIX },
            ]}
          >
            {brand.appName}
          </Text>
          {/* Espacio flexible: deja la hora a la derecha. */}
          <View style={{ flex: 1 }} />
          <Text style={[typography.caption, { color: colors.text.muted }]}>{timeLabel}</Text>
        </View>
        <Text numberOfLines={TITLE_MAX_LINES} style={[typography.labelLarge, { color: colors.text.primary }]}>
          {title}
        </Text>
        <Text numberOfLines={BODY_MAX_LINES} style={[typography.bodyMedium, { color: colors.text.muted }]}>
          {body}
        </Text>
      </View>
    </>
  );

  // Frase que lee el lector de pantalla en lugar de cada texto suelto.
  const a11yLabel = getPushNotificationLabel({ appName: brand.appName, timeLabel, title, body });

  if (!onPress) {
    return (
      <View style={cardStyle} accessible accessibilityLabel={a11yLabel}>
        {content}
      </View>
    );
  }

  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={a11yLabel}
      style={({ pressed }) => [cardStyle, pressed && { opacity: PRESSED_OPACITY }]}
    >
      {content}
    </Pressable>
  );
}
