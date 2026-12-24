// Organismo UndoToast del Figma (frame Overlay/Reserva cancelada): aviso con título, subtítulo,
// botón «Deshacer» y una barra de cuenta regresiva que se vacía en `durationMs`.
// La cuenta empieza al montarse. La posición y el ancho los pone ToastProvider.
import { useEffect, useState } from 'react';
import { Animated, Easing, Pressable, Text, View, type BoxShadowValue, type ViewStyle } from 'react-native';

import { darkColors, radius, spacing, useTheme } from '@shared/theme';

import { getCountdownFraction } from './undoToastMath';

export type UndoToastProps = {
  title: string;
  description: string;
  onUndo: () => void;
  /** Duración de la cuenta regresiva, en ms. */
  durationMs: number;
};

// Texto del Figma.
const UNDO_LABEL = 'Deshacer';

// Medidas del Figma (345 × 84). Las que coinciden con un token lo usan.
const UNDO_TOAST_HEIGHT = 84;
const UNDO_TOAST_RADIUS = radius.lg; // 20
const UNDO_TOAST_PADDING = spacing.lg; // 16
// Entre la fila de textos y botón (38) y la barra (4): 84 − 16 × 2 − 38 − 4 = 10. No hay token para 10.
const ROW_TO_BAR_GAP = 10;
const ROW_GAP = spacing.md; // 12
const BUTTON_WIDTH = 93;
const BUTTON_HEIGHT = 38;
const BUTTON_RADIUS = 12; // no hay token para 12
const BAR_HEIGHT = 4;
const BAR_RADIUS = 2; // no hay token para 2
// Sombra del Figma: 0, 10, desenfoque 24, #000D33 al 30 % (#000D334D). No hay token con esos valores.
const UNDO_TOAST_SHADOW: BoxShadowValue[] = [
  { offsetX: 0, offsetY: 10, blurRadius: 24, spreadDistance: 0, color: '#000D334D' },
];
// No está en el Figma: misma respuesta al toque que los demás organismos.
const PRESSED_OPACITY = 0.85;

// Colores del Figma: todos son tokens del modo oscuro, y el aviso es igual en los dos modos.
const COLORS = {
  background: darkColors.bg.surfaceAlt, // #1B2740
  title: darkColors.text.primary, // #F8FAFC
  description: darkColors.text.muted, // #94A3B8
  button: darkColors.brand.primary, // #FFC400
  buttonText: darkColors.brand.onPrimary, // #1A1A1A
  track: darkColors.border.default, // #33415E
  bar: darkColors.brand.primary, // #FFC400
};

export function UndoToast({ title, description, onUndo, durationMs }: UndoToastProps) {
  const { typography } = useTheme();
  // Milisegundos transcurridos de la cuenta regresiva.
  const [elapsed] = useState(() => new Animated.Value(0));

  useEffect(() => {
    const animation = Animated.timing(elapsed, {
      toValue: durationMs,
      duration: durationMs,
      easing: Easing.linear,
      useNativeDriver: true,
    });
    animation.start();
    return () => animation.stop();
  }, [elapsed, durationMs]);

  // La barra se encoge desde la izquierda según getCountdownFraction.
  const barScale = elapsed.interpolate({
    inputRange: [0, Math.max(durationMs, 1)],
    outputRange: [getCountdownFraction(0, durationMs), getCountdownFraction(durationMs, durationMs)],
    extrapolate: 'clamp',
  });

  const toastStyle: ViewStyle = {
    height: UNDO_TOAST_HEIGHT,
    padding: UNDO_TOAST_PADDING,
    gap: ROW_TO_BAR_GAP,
    borderRadius: UNDO_TOAST_RADIUS,
    backgroundColor: COLORS.background,
    boxShadow: UNDO_TOAST_SHADOW,
  };

  return (
    <View style={toastStyle} accessibilityLiveRegion="polite">
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: ROW_GAP }}>
        <View style={{ flex: 1 }} accessible>
          {/* Título del Figma: 14 semibold (= labelMedium). Subtítulo: 13 medium (= caption). */}
          <Text numberOfLines={1} style={[typography.labelMedium, { color: COLORS.title }]}>
            {title}
          </Text>
          <Text numberOfLines={1} style={[typography.caption, { color: COLORS.description }]}>
            {description}
          </Text>
        </View>
        <Pressable
          onPress={onUndo}
          accessibilityRole="button"
          accessibilityLabel={UNDO_LABEL}
          style={({ pressed }) => [
            {
              width: BUTTON_WIDTH,
              height: BUTTON_HEIGHT,
              borderRadius: BUTTON_RADIUS,
              backgroundColor: COLORS.button,
              alignItems: 'center',
              justifyContent: 'center',
            },
            pressed && { opacity: PRESSED_OPACITY },
          ]}
        >
          {/* Texto del Figma: 14 semibold (= labelMedium). */}
          <Text style={[typography.labelMedium, { color: COLORS.buttonText }]}>{UNDO_LABEL}</Text>
        </Pressable>
      </View>
      {/* Barra de cuenta regresiva: pista y barra que se vacía. Decorativa para el lector de pantalla. */}
      <View
        importantForAccessibility="no-hide-descendants"
        style={{ height: BAR_HEIGHT, borderRadius: BAR_RADIUS, backgroundColor: COLORS.track, overflow: 'hidden' }}
      >
        <Animated.View
          style={{
            flex: 1,
            borderRadius: BAR_RADIUS,
            backgroundColor: COLORS.bar,
            transformOrigin: 'left',
            transform: [{ scaleX: barScale }],
          }}
        />
      </View>
    </View>
  );
}
