// Molécula StopTimelineItem del Figma: una parada en la línea de tiempo de un viaje, 4 estados.
import type { ReactNode } from 'react';
import { Text, View, type TextStyle, type ViewStyle } from 'react-native';

import { spacing, useTheme, type ColorTokens, type Theme } from '@shared/theme';

export type StopTimelineState = 'done' | 'current' | 'next' | 'last';

export type StopTimelineItemProps = {
  state: StopTimelineState;
  name: string;
  /** Texto libre que viene del backend, por ejemplo "Pasó 06:38". */
  detail?: string;
  time?: string;
  /** Alto mínimo de la fila; la línea se ajusta. Por defecto 64, el del Figma. */
  minHeight?: number;
  /** Botón pequeño bajo la hora, por ejemplo "Recordarme" en Paradas de la ruta. */
  action?: ReactNode;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
// En el Figma el alto es 64 fijo; aquí es mínimo para que un nombre largo no se recorte.
const ROW_MIN_HEIGHT = 64;
const ROW_GAP = 14;
const RAIL_WIDTH = 24;
const LINE_WIDTH = 3;
const DOT_SIZE = 16;
const DOT_SIZE_CURRENT = 22;
const DOT_BORDER_CURRENT = 4;
const DOT_BORDER_NEXT = 3;
const TEXT_GAP = spacing['2xs']; // 2
// Botón bajo la hora: en el Figma empieza 6 más abajo que el detalle y termina a 277 del inicio de los textos.
const ACTION_TOP = 6;
const ACTION_ROW_MAX_WIDTH = 277;
// No está en el Figma: en una fila más baja el botón (28, desde y = 24) sube para quedar a 4 de la parada siguiente.
const ACTION_MIN_ROW_HEIGHT = 56;
const ACTION_TOP_MIN = -2;

type StateStyle = {
  dot: ViewStyle;
  /** undefined: sin línea (última parada). */
  line?: string;
  name: TextStyle;
  detail: string;
  time: string;
};

// Punto, línea y textos de cada estado.
function getStateStyle(
  state: StopTimelineState,
  colors: ColorTokens,
  typography: Theme['typography'],
  elevation: Theme['elevation'],
): StateStyle {
  const nextDot: ViewStyle = {
    width: DOT_SIZE,
    height: DOT_SIZE,
    backgroundColor: colors.bg.surface,
    borderWidth: DOT_BORDER_NEXT,
    borderColor: colors.border.default,
  };

  switch (state) {
    case 'done':
      return {
        dot: { width: DOT_SIZE, height: DOT_SIZE, backgroundColor: colors.status.success },
        line: colors.status.success,
        name: { ...typography.labelLarge, color: colors.text.primary },
        detail: colors.text.muted,
        time: colors.text.muted,
      };
    case 'current':
      return {
        dot: {
          width: DOT_SIZE_CURRENT,
          height: DOT_SIZE_CURRENT,
          backgroundColor: colors.status.warning,
          borderWidth: DOT_BORDER_CURRENT,
          borderColor: colors.bg.surface,
          ...elevation.glowAccent,
        },
        line: colors.border.divider,
        name: { ...typography.titleMedium, color: colors.text.primary },
        detail: colors.status.warningStrong,
        time: colors.text.primary,
      };
    case 'next':
      return {
        dot: nextDot,
        line: colors.border.divider,
        name: { ...typography.labelLarge, color: colors.text.muted },
        detail: colors.text.muted,
        time: colors.text.muted,
      };
    case 'last':
      // Igual que next, pero sin línea: no hay nada debajo de la última parada
      // (en el Figma la línea existe pero está oculta).
      return {
        dot: nextDot,
        name: { ...typography.labelLarge, color: colors.text.muted },
        detail: colors.text.muted,
        time: colors.text.muted,
      };
  }
}

export function StopTimelineItem({
  state,
  name,
  detail,
  time,
  minHeight = ROW_MIN_HEIGHT,
  action,
}: StopTimelineItemProps) {
  const { colors, typography, radius, elevation } = useTheme();
  const stateStyle = getStateStyle(state, colors, typography, elevation);

  // El lector de pantalla lee la fila entera: nombre, detalle y hora.
  const accessibilityLabel = [name, detail, time].filter(Boolean).join(', ');

  const accessibility = {
    accessible: true,
    accessibilityLabel,
    accessibilityState: state === 'current' ? { selected: true } : undefined,
  };
  const actionTop = Math.max(Math.min(ACTION_TOP, minHeight - ACTION_MIN_ROW_HEIGHT), ACTION_TOP_MIN);
  const nameText = <Text style={stateStyle.name}>{name}</Text>;
  const detailText = detail ? <Text style={[typography.caption, { color: stateStyle.detail }]}>{detail}</Text> : null;
  const timeText = time ? <Text style={[typography.labelMedium, { color: stateStyle.time }]}>{time}</Text> : null;

  return (
    <View
      style={{ alignSelf: 'stretch', flexDirection: 'row', alignItems: 'flex-start', gap: ROW_GAP, minHeight }}
      // Con botón, la fila no puede ser un solo elemento: el lector de pantalla no llegaría a él.
      {...(action ? undefined : accessibility)}
    >
      {/* Riel: el punto y la línea son decorativos (la fila ya lleva la etiqueta). */}
      <View style={{ width: RAIL_WIDTH, alignSelf: 'stretch', alignItems: 'center' }}>
        <View style={[stateStyle.dot, { borderRadius: radius.full }]} />
        {stateStyle.line && <View style={{ flex: 1, width: LINE_WIDTH, backgroundColor: stateStyle.line }} />}
      </View>

      {action ? (
        <View style={{ flex: 1, gap: TEXT_GAP }}>
          <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: ROW_GAP }} {...accessibility}>
            <View style={{ flex: 1 }}>{nameText}</View>
            {timeText}
          </View>
          {/* El detalle y el botón comparten la línea: si no caben, el detalle pasa a otra y no quedan encimados. */}
          <View
            style={{
              flexDirection: 'row',
              alignItems: 'flex-start',
              justifyContent: 'space-between',
              maxWidth: ACTION_ROW_MAX_WIDTH,
            }}
          >
            {/* Ya va en la etiqueta de la línea de arriba. */}
            <View
              accessibilityElementsHidden
              importantForAccessibility="no-hide-descendants"
              style={{ flexShrink: 1 }}
            >
              {detailText}
            </View>
            <View style={{ marginTop: actionTop }}>{action}</View>
          </View>
        </View>
      ) : (
        <>
          <View style={{ flex: 1, gap: TEXT_GAP }}>
            {nameText}
            {detailText}
          </View>
          {timeText}
        </>
      )}
    </View>
  );
}
