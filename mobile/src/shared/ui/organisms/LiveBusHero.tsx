// Organismo LiveBusHero del Figma: el bus en vivo sobre el mapa, con la píldora "En vivo", el código de la ruta
// y un panel con los minutos de llegada a tu parada.
import type { ReactNode } from 'react';
import { Pressable, StyleSheet, Text, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { RouteBadge, type RouteBadgeLine } from '@shared/ui/atoms';

import { getLiveBusHeroLabel } from './organismLabels';

export type LiveBusHeroProps = {
  busNumber: string;
  line: RouteBadgeLine;
  /** Código de la ruta, por ejemplo "N1". */
  lineLabel: string;
  etaMinutes: number;
  stopName: string;
  /** Por ejemplo "Sal de casa a las 06:20 · caminas 4 min". Hasta 2 líneas. */
  detail: string;
  /** Incluye el "hace", por ejemplo "hace 1 s": se muestra "Actualizado hace 1 s". */
  updatedLabel: string;
  /** El mapa: se dibuja detrás de todo y ocupa la tarjeta entera. Su accesibilidad la maneja quien lo pasa. */
  children?: ReactNode;
  /** No está en el Figma: si se pasa, toda la tarjeta es un botón. El mapa no debe capturar los toques. */
  onPress?: () => void;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const HERO_HEIGHT = 232;
const HERO_RADIUS = 24; // no hay token para 24
const EDGE_OFFSET = spacing.md; // 12: distancia de la píldora y del panel a los bordes
const LIVE_PILL_GAP = 6;
const LIVE_PILL_PADDING_VERTICAL = 6;
const LIVE_PILL_PADDING_RIGHT = spacing.md; // 12
const LIVE_PILL_PADDING_LEFT = 10;
const LIVE_DOT_SIZE = 8;
const ROUTE_BADGE_TOP = 14;
// Desviación del Figma: allí queda a 9 del borde derecho; 12 es simétrico con la píldora "En vivo".
const ROUTE_BADGE_RIGHT = spacing.md; // 12
// Desviación del Figma: allí el panel de llegada queda a 9 del borde derecho (321 de ancho en 342).
// Se usa EDGE_OFFSET (12) a los dos lados para que sea simétrico con la píldora "En vivo", igual que el RouteBadge.
const PANEL_RADIUS = 18; // no hay token para 18
const PANEL_PADDING_VERTICAL = spacing.md; // 12
const PANEL_PADDING_HORIZONTAL = spacing.lg; // 16
const PANEL_GAP = 14; // no hay token para 14
const ETA_GAP = 3;
const TEXTS_GAP = spacing['2xs']; // 2
// Misma respuesta al toque que TripCard.
const PRESSED_OPACITY = 0.85;

export function LiveBusHero(props: LiveBusHeroProps) {
  const { busNumber, line, lineLabel, etaMinutes, stopName, detail, updatedLabel, children, onPress } = props;
  const { colors, typography, radius } = useTheme();

  // Una sola capa: el Figma no trae sombra, así que el recorte no corta nada.
  const heroStyle: ViewStyle = {
    // Ancho del contenedor: el Figma usa 342, pero no se fija.
    alignSelf: 'stretch',
    height: HERO_HEIGHT,
    borderRadius: HERO_RADIUS,
    overflow: 'hidden',
    // Desviación del Figma: en lugar de la imagen del mapa, un color liso mientras no llegue el mapa (children).
    backgroundColor: colors.map.land,
  };

  const content = (
    <>
      {/* El mapa, detrás de todo. Ternario con null: con children "" o 0 un && dejaría un texto suelto
          y React Native daría error. */}
      {children ? <View style={StyleSheet.absoluteFill}>{children}</View> : null}

      <View
        style={{
          position: 'absolute',
          left: EDGE_OFFSET,
          top: EDGE_OFFSET,
          flexDirection: 'row',
          alignItems: 'center',
          gap: LIVE_PILL_GAP,
          paddingVertical: LIVE_PILL_PADDING_VERTICAL,
          paddingRight: LIVE_PILL_PADDING_RIGHT,
          paddingLeft: LIVE_PILL_PADDING_LEFT,
          borderRadius: radius.full,
          backgroundColor: colors.bg.surface,
        }}
      >
        <View
          style={{
            width: LIVE_DOT_SIZE,
            height: LIVE_DOT_SIZE,
            borderRadius: LIVE_DOT_SIZE / 2,
            backgroundColor: colors.status.success,
          }}
        />
        <Text style={[typography.labelSmall, { color: colors.text.primary }]}>En vivo · Bus {busNumber}</Text>
      </View>

      <View style={{ position: 'absolute', top: ROUTE_BADGE_TOP, right: ROUTE_BADGE_RIGHT }}>
        <RouteBadge line={line} label={lineLabel} />
      </View>

      <View
        style={{
          position: 'absolute',
          left: EDGE_OFFSET,
          right: EDGE_OFFSET,
          bottom: EDGE_OFFSET,
          flexDirection: 'row',
          alignItems: 'center',
          gap: PANEL_GAP,
          paddingVertical: PANEL_PADDING_VERTICAL,
          paddingHorizontal: PANEL_PADDING_HORIZONTAL,
          borderRadius: PANEL_RADIUS,
          backgroundColor: colors.bg.surface,
        }}
      >
        {/* Minutos y "min" alineados por la línea base del texto. */}
        <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: ETA_GAP }}>
          <Text style={[typography.numericEta, { color: colors.text.primary }]}>{etaMinutes}</Text>
          <Text style={[typography.titleMedium, { color: colors.text.primary }]}>min</Text>
        </View>

        {/* Ocupa el espacio que queda. */}
        <View style={{ flex: 1, gap: TEXTS_GAP }}>
          <Text style={[typography.labelMedium, { color: colors.text.primary }]}>Llega a tu parada, {stopName}</Text>
          <Text numberOfLines={2} style={[typography.caption, { color: colors.text.muted }]}>
            {detail}
          </Text>
          <Text style={[typography.caption, { color: colors.status.success }]}>Actualizado {updatedLabel}</Text>
        </View>
      </View>
    </>
  );

  // Se lee como un solo elemento, con todos sus datos.
  const a11yLabel = getLiveBusHeroLabel(props);

  return onPress ? (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={a11yLabel}
      style={({ pressed }) => [heroStyle, pressed && { opacity: PRESSED_OPACITY }]}
    >
      {content}
    </Pressable>
  ) : (
    <View style={heroStyle} accessible accessibilityLabel={a11yLabel}>
      {content}
    </View>
  );
}
