// Molécula SlideToConfirm del Figma: pista con perilla que se desliza para iniciar o finalizar un viaje.
import { useRef } from 'react';
import {
  Animated,
  PanResponder,
  Text,
  View,
  type AccessibilityActionEvent,
  type BoxShadowValue,
  type LayoutChangeEvent,
  type ViewStyle,
} from 'react-native';

import { spacing, useTheme, type ColorTokens } from '@shared/theme';
import { Icon, type IconName } from '@shared/ui/atoms';

export type SlideToConfirmAction = 'start' | 'end';

export type SlideToConfirmProps = {
  action: SlideToConfirmAction;
  onConfirm: () => void;
  /** Baja la opacidad a 0.5 y bloquea el gesto (por ejemplo, mientras se envía la petición). */
  disabled?: boolean;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const TRACK_HEIGHT = 64;
// Distancia de la perilla al borde de la pista: a la izquierda al inicio y a la derecha al final del recorrido.
const KNOB_EDGE_MARGIN = 6;
const TRACK_PADDING_LEFT = KNOB_EDGE_MARGIN;
// Solo da espacio a los chevrons; no cuenta para el recorrido de la perilla.
const TRACK_PADDING_RIGHT = 18;
const TRACK_GAP = spacing.xs; // 4
const KNOB_SIZE = 52;
const KNOB_RADIUS = 22;
const KNOB_ICON_SIZE = 22;
const CHEVRON_SIZE = 20;
const CHEVRON_FIRST_OPACITY = 0.6;
const CHEVRON_SECOND_OPACITY = 0.35;
const DISABLED_OPACITY = 0.5;
// Parte del recorrido que hay que pasar para confirmar.
const CONFIRM_THRESHOLD = 0.85;

// Sombra exacta del Figma: en el Figma es verde también en la variante roja, y se respeta tal cual.
const TRACK_SHADOW: BoxShadowValue[] = [
  { offsetX: 0, offsetY: 10, blurRadius: 24, spreadDistance: 0, color: '#0D80404D' },
];

type ActionStyle = { track: string; knobIcon: IconName; knobIconColor: string; foreground: string; label: string };

// Colores, ícono y texto de cada variante.
function getActionStyle(action: SlideToConfirmAction, colors: ColorTokens): ActionStyle {
  switch (action) {
    case 'start':
      return {
        track: colors.status.success,
        knobIcon: 'play',
        knobIconColor: colors.status.success,
        foreground: colors.status.onSuccess,
        label: 'Desliza para iniciar viaje',
      };
    case 'end':
      return {
        track: colors.status.danger,
        knobIcon: 'square',
        knobIconColor: colors.status.danger,
        foreground: colors.status.onDanger,
        label: 'Desliza para finalizar viaje',
      };
  }
}

export function SlideToConfirm({ action, onConfirm, disabled = false }: SlideToConfirmProps) {
  const { colors, typography, radius } = useTheme();
  const actionStyle = getActionStyle(action, colors);

  // Gesto: es lo único que el Figma no puede mostrar. Decisión mínima: la perilla se arrastra solo en
  // horizontal (PanResponder + Animated, sin librerías). Al soltar, si pasó CONFIRM_THRESHOLD del
  // recorrido se llama onConfirm y vuelve al inicio; si no, vuelve con un resorte. Sin otros efectos.
  const translateX = useRef(new Animated.Value(0)).current;
  const maxTravel = useRef(0);
  // Refs para que el PanResponder (creado una sola vez) lea siempre los valores actuales.
  const onConfirmRef = useRef(onConfirm);
  const disabledRef = useRef(disabled);
  onConfirmRef.current = onConfirm;
  disabledRef.current = disabled;

  const springBack = () => {
    Animated.spring(translateX, { toValue: 0, useNativeDriver: true }).start();
  };

  const panResponder = useRef(
    PanResponder.create({
      onStartShouldSetPanResponder: () => !disabledRef.current,
      onMoveShouldSetPanResponder: () => !disabledRef.current,
      onPanResponderMove: (_, gesture) => {
        translateX.setValue(Math.min(Math.max(gesture.dx, 0), maxTravel.current));
      },
      onPanResponderRelease: (_, gesture) => {
        if (maxTravel.current > 0 && gesture.dx >= maxTravel.current * CONFIRM_THRESHOLD) {
          onConfirmRef.current();
          translateX.setValue(0);
        } else {
          springBack();
        }
      },
      onPanResponderTerminate: springBack,
    }),
  ).current;

  // Recorrido máximo: ancho de la pista menos la perilla y un margen de 6 a cada lado, para que al final
  // quede a 6 del borde derecho, simétrica a su posición inicial (el padding derecho de 18 no cuenta).
  const handleLayout = (event: LayoutChangeEvent) => {
    maxTravel.current = Math.max(event.nativeEvent.layout.width - KNOB_SIZE - KNOB_EDGE_MARGIN * 2, 0);
  };

  const handleAccessibilityAction = (event: AccessibilityActionEvent) => {
    if (event.nativeEvent.actionName === 'activate' && !disabled) onConfirm();
  };

  const trackStyle: ViewStyle = {
    alignSelf: 'stretch',
    flexDirection: 'row',
    alignItems: 'center',
    gap: TRACK_GAP,
    height: TRACK_HEIGHT,
    paddingLeft: TRACK_PADDING_LEFT,
    paddingRight: TRACK_PADDING_RIGHT,
    borderRadius: radius.xl,
    backgroundColor: actionStyle.track,
    boxShadow: TRACK_SHADOW,
    ...(disabled && { opacity: DISABLED_OPACITY }),
  };

  return (
    // Accesibilidad (no cambia lo visual): el lector de pantalla lo trata como un botón que confirma.
    <View
      style={trackStyle}
      onLayout={handleLayout}
      accessible
      accessibilityRole="button"
      accessibilityLabel={actionStyle.label}
      accessibilityState={{ disabled }}
      accessibilityActions={[{ name: 'activate' }]}
      onAccessibilityAction={handleAccessibilityAction}
    >
      <Animated.View
        {...panResponder.panHandlers}
        style={{
          width: KNOB_SIZE,
          height: KNOB_SIZE,
          borderRadius: KNOB_RADIUS,
          backgroundColor: colors.text.onBrand,
          alignItems: 'center',
          justifyContent: 'center',
          // Por encima del texto y los chevrons al arrastrarla.
          zIndex: 1,
          transform: [{ translateX }],
        }}
      >
        <Icon name={actionStyle.knobIcon} size={KNOB_ICON_SIZE} color={actionStyle.knobIconColor} />
      </Animated.View>

      <Text style={[typography.labelLarge, { flex: 1, color: actionStyle.foreground }]}>{actionStyle.label}</Text>

      <View style={{ opacity: CHEVRON_FIRST_OPACITY }}>
        <Icon name="chevron-right" size={CHEVRON_SIZE} color={actionStyle.foreground} />
      </View>
      <View style={{ opacity: CHEVRON_SECOND_OPACITY }}>
        <Icon name="chevron-right" size={CHEVRON_SIZE} color={actionStyle.foreground} />
      </View>
    </View>
  );
}
