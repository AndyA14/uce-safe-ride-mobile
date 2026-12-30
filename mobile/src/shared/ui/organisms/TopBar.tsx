// Organismo TopBar del Figma: barra superior con 2 variantes ("Tipo").
// greeting: avatar, saludo y nombre. back: botón para volver y título. Ambas con el botón de notificaciones.
import type { ReactNode } from 'react';
import { Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Avatar, IconButton } from '@shared/ui/atoms';

type GreetingTopBar = {
  variant: 'greeting';
  /** Texto pequeño de arriba, por ejemplo "Buenos días". */
  greeting: string;
  /** Se muestra debajo del saludo; el avatar usa su inicial. */
  name: string;
};

type BackTopBar = {
  variant: 'back';
  title: string;
  onBackPress: () => void;
  /** Líneas que puede ocupar el título. Por defecto 1; Paradas de la ruta usa 2, como en el Figma. */
  titleLines?: 1 | 2;
  /** Cuánto puede crecer el título con la letra grande del sistema. Por defecto, sin tope; con 2 líneas, 1,14. */
  titleMaxFontScale?: number;
  /** Botón a la derecha del título, por ejemplo un IconButton. */
  action?: ReactNode;
};

export type TopBarProps = (GreetingTopBar | BackTopBar) & {
  /** Si no se pasa, no se muestra la campana (en el Figma siempre aparece). */
  onNotificationsPress?: () => void;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const BAR_HEIGHT = 64;
const BAR_PADDING_HORIZONTAL = spacing.xl; // 24
const BAR_GAP = spacing.md; // 12
// No está en el Figma: con letra grande, dos líneas (56) no pasan del alto de la barra.
const TWO_LINES_MAX_FONT_SCALE = 64 / 56;

export function TopBar(props: TopBarProps) {
  const { colors, typography } = useTheme();
  const { onNotificationsPress } = props;

  const barStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 390, pero no se fija.
    alignSelf: 'stretch',
    flexDirection: 'row',
    alignItems: 'center',
    height: BAR_HEIGHT,
    paddingHorizontal: BAR_PADDING_HORIZONTAL,
    gap: BAR_GAP,
  };

  // numberOfLines={1} no está en el Figma: evita que un texto largo agrande la barra.
  return (
    <View style={barStyle}>
      {props.variant === 'greeting' ? (
        <>
          <Avatar name={props.name} size="md" />
          {/* Ocupa el espacio que queda; saludo y nombre sin separación. */}
          <View style={{ flex: 1 }}>
            <Text numberOfLines={1} style={[typography.overline, { color: colors.text.muted }]}>
              {props.greeting}
            </Text>
            <Text numberOfLines={1} style={[typography.titleMedium, { color: colors.text.primary }]}>
              {props.name}
            </Text>
          </View>
        </>
      ) : (
        <>
          <IconButton icon="chevron-left" variant="surface" onPress={props.onBackPress} accessibilityLabel="Volver" />
          <Text
            numberOfLines={props.titleLines ?? 1}
            maxFontSizeMultiplier={props.titleMaxFontScale ?? (props.titleLines === 2 ? TWO_LINES_MAX_FONT_SCALE : undefined)}
            accessibilityRole="header"
            style={[typography.titleLarge, { flex: 1, color: colors.text.primary }]}
          >
            {props.title}
          </Text>
          {props.action}
        </>
      )}
      {/* Desviación del Figma: la campana solo aparece si hay qué hacer al tocarla. */}
      {onNotificationsPress && (
        <IconButton icon="bell" variant="surface" onPress={onNotificationsPress} accessibilityLabel="Notificaciones" />
      )}
    </View>
  );
}
