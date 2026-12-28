// Panel inferior arrastrable de las pantallas de mapa del Figma
// (Estudiante/Mapa en vivo, Admin/Flota en vivo, Conductor/Navegación).
// Pegado al borde inferior, con 3 alturas de anclaje y un grabber para arrastrarlo.
// Componente interno: no se exporta en index.ts, lo usan las plantillas de esta carpeta.
import { useCallback, useEffect, useMemo, useRef, useState, type ComponentRef, type ReactNode } from 'react';
import { Animated, PanResponder, ScrollView, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';

import {
  SHEET_DEFAULT_INDEX,
  SHEET_SNAP_POINTS,
  clampHeight,
  clampSnapPoints,
  getRevealRange,
  getTargetSnap,
} from './bottomSheetMath';

type BottomSheetProps = {
  children: ReactNode;
  /**
   * Primera parte del contenido, lo único que se ve en la altura mínima: children aparece con fundido al subir
   * a la media. Sin peek, todo el contenido se ve siempre. Debe caber en la altura mínima, sobre la BottomNav.
   */
  peek?: ReactNode;
  /** Alturas de anclaje. Por defecto 174, 352 y 584. */
  snapPoints?: readonly number[];
  /** Altura inicial, como índice de snapPoints. Por defecto la media. */
  initialIndex?: number;
  /** Altura máxima permitida: ningún punto la pasa. */
  maxHeight: number;
  /** Relleno inferior del contenido (por ejemplo, el área segura). */
  bottomInset: number;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const SHEET_RADIUS = 32; // no hay token para 32
const SHEET_PADDING_HORIZONTAL = spacing.xl; // 24
const SHEET_PADDING_TOP = 10; // no hay token para 10
const GRABBER_WIDTH = 44;
const GRABBER_HEIGHT = 5;
const GRABBER_RADIUS = 3; // no hay token para 3
// No está en el Figma: alto mínimo de la zona táctil del grabber, para que sea fácil de tomar.
const GRABBER_TOUCH_HEIGHT = 28;
// No está en el Figma: duración de la animación hasta la altura de anclaje.
const SNAP_DURATION_MS = 220;

export function BottomSheet({
  children,
  peek,
  snapPoints = SHEET_SNAP_POINTS,
  initialIndex = SHEET_DEFAULT_INDEX,
  maxHeight,
  bottomInset,
}: BottomSheetProps) {
  const { colors, elevation } = useTheme();

  const points = useMemo(() => clampSnapPoints(snapPoints, maxHeight), [snapPoints, maxHeight]);
  const initialHeight = points[Math.min(Math.max(initialIndex, 0), points.length - 1)] ?? 0;

  // La altura no admite useNativeDriver: se anima en JS (useNativeDriver: false).
  const [height] = useState(() => new Animated.Value(initialHeight));
  // Altura actual, para el reajuste al cambiar los puntos (solo se lee en un efecto).
  const currentHeight = useRef(initialHeight);

  const minHeight = points[0] ?? 0;
  const maxSnap = points[points.length - 1] ?? 0;

  // No está en el Figma, que no define el contenido de la altura mínima: con peek, ahí se oculta el resto,
  // porque la BottomNav lo taparía a medias.
  const hasPeek = Boolean(peek);
  const revealRange = useMemo(() => (hasPeek ? getRevealRange(points) : undefined), [hasPeek, points]);
  const contentOpacity = useMemo(
    () =>
      revealRange ? height.interpolate({ inputRange: revealRange, outputRange: [0, 1], extrapolate: 'clamp' }) : 1,
    [height, revealRange],
  );
  // En la altura mínima lo oculto tampoco se toca, ni se lee, ni se desplaza.
  const [isAtMinHeight, setIsAtMinHeight] = useState(initialHeight <= minHeight);
  const isContentHidden = revealRange !== undefined && isAtMinHeight;

  // Altura elegida al soltar. Si es la mínima, el contenido vuelve arriba mientras baja, para que se vea peek.
  const [releasedTo, setReleasedTo] = useState(initialHeight);
  const scrollRef = useRef<ComponentRef<typeof ScrollView>>(null);
  useEffect(() => {
    if (revealRange && releasedTo === minHeight) scrollRef.current?.scrollTo({ y: 0, animated: true });
  }, [revealRange, releasedTo, minHeight]);

  useEffect(() => {
    const id = height.addListener(({ value }) => {
      currentHeight.current = value;
      setIsAtMinHeight(value <= minHeight);
    });
    return () => height.removeListener(id);
  }, [height, minHeight]);

  // Mientras se arrastra, la altura dibujada no sale del rango de los puntos
  // (equivale a clampHeight sobre la altura de inicio menos lo que bajó el dedo).
  const clampedHeight = useMemo(
    () =>
      minHeight < maxSnap
        ? height.interpolate({ inputRange: [minHeight, maxSnap], outputRange: [minHeight, maxSnap], extrapolate: 'clamp' })
        : minHeight,
    [height, minHeight, maxSnap],
  );

  // No está en el Figma: la animación hasta el punto de anclaje (timing de 220 ms).
  const animateTo = useCallback(
    (target: number) => {
      Animated.timing(height, { toValue: target, duration: SNAP_DURATION_MS, useNativeDriver: false }).start();
    },
    [height],
  );

  // Si cambia maxHeight o los puntos (por ejemplo, al girar) y la altura queda fuera
  // del rango, vuelve al punto válido más cercano.
  useEffect(() => {
    if (points.length === 0) return;
    const current = currentHeight.current;
    if (current < minHeight || current > maxSnap) animateTo(getTargetSnap(current, 0, points));
  }, [points, minHeight, maxSnap, animateTo]);

  // No está en el Figma: el arrastre es solo desde el grabber, para no chocar con el scroll del contenido.
  // Al empezar, la altura actual pasa al offset del valor animado y el arrastre se suma encima;
  // al soltar se juntan de nuevo y se anima hasta el punto elegido.
  const panResponder = useMemo(() => {
    const release = (velocityY: number) => {
      height.flattenOffset();
      height.stopAnimation((value) => {
        // La animación parte de la altura que se ve, no de la que pasó del rango.
        const visible = clampHeight(value, minHeight, maxSnap);
        height.setValue(visible);
        const target = getTargetSnap(visible, velocityY, points);
        setReleasedTo(target);
        animateTo(target);
      });
    };

    return PanResponder.create({
      onMoveShouldSetPanResponder: () => true,
      onPanResponderGrant: () => {
        height.stopAnimation();
        height.extractOffset();
      },
      onPanResponderMove: (_, gesture) => {
        // Si el dedo baja (dy positivo), el panel se achica.
        height.setValue(-gesture.dy);
      },
      onPanResponderRelease: (_, gesture) => release(gesture.vy),
      onPanResponderTerminate: (_, gesture) => release(gesture.vy),
    });
  }, [height, animateTo, points, minHeight, maxSnap]);

  // Capa exterior: posición, alto, esquinas y sombra.
  // Sombra del Figma: 0, 8, desenfoque 32 al 10 % (= elevation2).
  const sheetStyle: ViewStyle = {
    position: 'absolute',
    left: 0,
    right: 0,
    bottom: 0,
    borderTopLeftRadius: SHEET_RADIUS,
    borderTopRightRadius: SHEET_RADIUS,
    backgroundColor: colors.bg.surface,
    ...elevation.elevation2,
  };

  // Capa interior: recorta el contenido a las esquinas redondeadas. Va aparte para que
  // overflow: hidden no recorte también la sombra.
  const clipStyle: ViewStyle = {
    flex: 1,
    borderTopLeftRadius: SHEET_RADIUS,
    borderTopRightRadius: SHEET_RADIUS,
    overflow: 'hidden',
  };

  const grabberZoneStyle: ViewStyle = {
    minHeight: GRABBER_TOUCH_HEIGHT,
    paddingTop: SHEET_PADDING_TOP,
    alignItems: 'center',
  };

  const contentStyle: ViewStyle = {
    paddingHorizontal: SHEET_PADDING_HORIZONTAL,
    paddingBottom: bottomInset,
  };

  return (
    <Animated.View style={[sheetStyle, { height: clampedHeight }]}>
      <View style={clipStyle}>
        <View style={grabberZoneStyle} {...panResponder.panHandlers}>
          {/* Color del Figma #CBD5E1 (= border.default). */}
          <View
            style={{
              width: GRABBER_WIDTH,
              height: GRABBER_HEIGHT,
              borderRadius: GRABBER_RADIUS,
              backgroundColor: colors.border.default,
            }}
          />
        </View>
        {/* No está en el Figma: el Figma no define el scroll del panel; se añade porque en horizontal
            el contenido no cabe. Así siempre se llega a él por encima de la BottomNav.
            El arrastre sigue siendo solo desde el grabber. */}
        <ScrollView
          ref={scrollRef}
          scrollEnabled={!isContentHidden}
          style={{ flex: 1 }}
          contentContainerStyle={contentStyle}
          showsVerticalScrollIndicator={false}
          keyboardShouldPersistTaps="handled"
        >
          {peek}
          {hasPeek ? (
            <Animated.View
              style={{ opacity: contentOpacity }}
              pointerEvents={isContentHidden ? 'none' : 'auto'}
              accessibilityElementsHidden={isContentHidden}
              importantForAccessibility={isContentHidden ? 'no-hide-descendants' : 'auto'}
            >
              {children}
            </Animated.View>
          ) : (
            children
          )}
        </ScrollView>
      </View>
    </Animated.View>
  );
}
