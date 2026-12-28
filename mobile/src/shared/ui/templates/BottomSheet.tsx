// Panel inferior arrastrable de las pantallas de mapa del Figma
// (Estudiante/Mapa en vivo, Admin/Flota en vivo, Conductor/Navegación).
// Pegado al borde inferior, con 3 alturas de anclaje y un grabber para arrastrarlo.
// Componente interno: no se exporta en index.ts, lo usan las plantillas de esta carpeta.
import { useCallback, useEffect, useMemo, useRef, useState, type ComponentRef, type ReactNode } from 'react';
import { LinearGradient } from 'expo-linear-gradient';
import { Animated, PanResponder, ScrollView, View, type ViewStyle } from 'react-native';

import { spacing, useTheme } from '@shared/theme';

import {
  SHEET_DEFAULT_INDEX,
  SHEET_SNAP_POINTS,
  clampHeight,
  clampSnapPoints,
  getMatchingSnap,
  getRevealRange,
  getSnapHeight,
  getTargetSnap,
  withMidHeight,
} from './bottomSheetMath';

type BottomSheetProps = {
  children: ReactNode;
  /**
   * Primera parte del contenido, lo único que se ve en la altura mínima: children aparece con fundido al subir
   * a la media. Sin peek, todo el contenido se ve siempre. Debe caber en la altura mínima, sobre la BottomNav.
   */
  peek?: ReactNode;
  /**
   * Aviso encima de peek. Al abrirse (isBannerVisible) empuja lo de abajo, y en la altura mínima no se ve.
   * Se pasa siempre, también cerrado, para que el cierre se pueda animar.
   */
  banner?: ReactNode;
  /** Por defecto false. */
  isBannerVisible?: boolean;
  /** Reemplaza la altura media. Si el panel está en ella cuando cambia, va a la nueva. */
  midHeight?: number;
  /** Alturas de anclaje. Por defecto 174, 352 y 584. */
  snapPoints?: readonly number[];
  /** Altura inicial, como índice de snapPoints. Por defecto la media. */
  initialIndex?: number;
  /**
   * Altura pedida desde afuera, como índice de snapPoints: el panel va a ella cuando cambia y después se puede
   * arrastrar igual. undefined: no pide ninguna. Si hay menos alturas, usa la mayor.
   */
  snapIndex?: number;
  /**
   * Se llama cuando el panel, arrastrado por la persona, termina de bajar a la altura mínima. Con una sola altura
   * (horizontal y 1:1), tras cualquier arrastre del grabber. Debe ser estable (useCallback): si cambia durante
   * un arrastre, lo corta.
   */
  onCollapse?: () => void;
  /** Altura máxima permitida: ningún punto la pasa. */
  maxHeight: number;
  /** Lo que tapan abajo la BottomNav y la barra del sistema: el contenido se desplaza solo por encima. */
  bottomInset: number;
  /** Espacio entre el final del contenido y bottomInset; ahí se desvanece lo que sigue. Por defecto 0. */
  contentBottomGap?: number;
  /** Áreas seguras de los lados: se suman al margen lateral. Por defecto 0. */
  leftInset?: number;
  rightInset?: number;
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
// Entre el aviso y lo que sigue: 16 en el Figma (del aviso al grabber).
const BANNER_GAP = spacing.lg;

export function BottomSheet({
  children,
  peek,
  banner,
  isBannerVisible = false,
  midHeight,
  snapPoints = SHEET_SNAP_POINTS,
  initialIndex = SHEET_DEFAULT_INDEX,
  snapIndex,
  onCollapse,
  maxHeight,
  bottomInset,
  contentBottomGap = 0,
  leftInset = 0,
  rightInset = 0,
}: BottomSheetProps) {
  const { colors, elevation } = useTheme();

  const basePoints = useMemo(() => clampSnapPoints(snapPoints, maxHeight), [snapPoints, maxHeight]);
  const points = useMemo(() => withMidHeight(basePoints, midHeight), [basePoints, midHeight]);
  const initialHeight = getSnapHeight(points, snapIndex ?? initialIndex);

  // La altura no admite useNativeDriver: se anima en JS (useNativeDriver: false).
  const [height] = useState(() => new Animated.Value(initialHeight));
  // Altura actual, para el reajuste al cambiar los puntos (solo se lee en un efecto).
  const currentHeight = useRef(initialHeight);

  const minHeight = points[0] ?? 0;
  const maxSnap = points[points.length - 1] ?? 0;

  // No está en el Figma, que no define el contenido de la altura mínima: con peek, ahí se oculta el resto,
  // porque la BottomNav lo taparía a medias.
  const hasPeek = Boolean(peek);
  // Con las alturas de siempre, sin midHeight: así el contenido no parpadea cuando midHeight cambia.
  const revealRange = useMemo(() => (hasPeek ? getRevealRange(basePoints) : undefined), [hasPeek, basePoints]);
  const contentOpacity = useMemo(
    () =>
      revealRange ? height.interpolate({ inputRange: revealRange, outputRange: [0, 1], extrapolate: 'clamp' }) : 1,
    [height, revealRange],
  );
  // En la altura mínima lo oculto tampoco se toca, ni se lee, ni se desplaza.
  const [isAtMinHeight, setIsAtMinHeight] = useState(initialHeight <= minHeight);
  const isContentHidden = revealRange !== undefined && isAtMinHeight;

  // Altura elegida al soltar. Si es la mínima, el contenido vuelve arriba mientras baja, para que se vea peek.
  // Es un objeto para que cuente cada vez que se suelta, aunque la altura se repita.
  const [release, setRelease] = useState({ target: initialHeight });
  const scrollRef = useRef<ComponentRef<typeof ScrollView>>(null);
  useEffect(() => {
    if (revealRange && release.target === minHeight) scrollRef.current?.scrollTo({ y: 0, animated: true });
  }, [revealRange, release, minHeight]);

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
    (target: number, onEnd?: () => void) => {
      Animated.timing(height, { toValue: target, duration: SNAP_DURATION_MS, useNativeDriver: false }).start(
        // Si otro arrastre la interrumpe, no terminó.
        ({ finished }) => finished && onEnd?.(),
      );
    },
    [height],
  );

  // Si cambian los puntos (otro maxHeight u otra midHeight), el panel pasa al del mismo puesto.
  const previousPoints = useRef(points);
  useEffect(() => {
    const previous = previousPoints.current;
    if (previous === points) return;
    previousPoints.current = points;
    const current = currentHeight.current;
    const target = getMatchingSnap(current, previous, points);
    if (target !== current) animateTo(target);
  }, [points, animateTo]);

  // Altura pedida desde afuera. El contenido suele cambiar con ella, así que se muestra desde arriba.
  const previousSnapIndex = useRef(snapIndex);
  useEffect(() => {
    // Solo cuando cambia snapIndex: si cambian los puntos, el panel ya se ajusta en el efecto de arriba.
    if (previousSnapIndex.current === snapIndex) return;
    previousSnapIndex.current = snapIndex;
    if (snapIndex === undefined) return;
    scrollRef.current?.scrollTo({ y: 0, animated: false });
    animateTo(getSnapHeight(points, snapIndex));
  }, [snapIndex, points, animateTo]);

  // No está en el Figma: el arrastre es solo desde el grabber, para no chocar con el scroll del contenido.
  // Al empezar, la altura actual pasa al offset del valor animado y el arrastre se suma encima;
  // al soltar se juntan de nuevo y se anima hasta el punto elegido.
  const panResponder = useMemo(() => {
    const settle = (velocityY: number) => {
      height.flattenOffset();
      height.stopAnimation((value) => {
        // La animación parte de la altura que se ve, no de la que pasó del rango.
        const visible = clampHeight(value, minHeight, maxSnap);
        height.setValue(visible);
        const target = getTargetSnap(visible, velocityY, points);
        setRelease({ target });
        animateTo(target, target === minHeight ? onCollapse : undefined);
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
      onPanResponderRelease: (_, gesture) => settle(gesture.vy),
      onPanResponderTerminate: (_, gesture) => settle(gesture.vy),
    });
  }, [height, animateTo, points, minHeight, maxSnap, onCollapse]);

  // No está en el Figma: el aviso se abre y se cierra con la misma animación que lleva el panel a su nueva altura
  // media, así lo de abajo no se mueve en la pantalla.
  const [bannerOpen] = useState(() => new Animated.Value(isBannerVisible ? 1 : 0));
  const [bannerHeight, setBannerHeight] = useState(0);
  useEffect(() => {
    Animated.timing(bannerOpen, {
      toValue: isBannerVisible ? 1 : 0,
      duration: SNAP_DURATION_MS,
      useNativeDriver: false,
    }).start();
  }, [bannerOpen, isBannerVisible]);
  // De 0 a 1: también se cierra al bajar a la altura mínima, igual que el resto del contenido.
  const bannerVisibility = useMemo(() => Animated.multiply(bannerOpen, contentOpacity), [bannerOpen, contentOpacity]);
  const bannerStyle = useMemo(
    () => ({ height: Animated.multiply(bannerVisibility, bannerHeight), opacity: bannerVisibility }),
    [bannerVisibility, bannerHeight],
  );
  const isBannerHidden = !isBannerVisible || isContentHidden;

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
    // Centrado en lo que dejan libre las áreas seguras, igual que el contenido.
    paddingLeft: leftInset,
    paddingRight: rightInset,
  };

  const contentStyle: ViewStyle = {
    paddingLeft: SHEET_PADDING_HORIZONTAL + leftInset,
    paddingRight: SHEET_PADDING_HORIZONTAL + rightInset,
    paddingBottom: contentBottomGap,
  };

  // No está en el Figma: el contenido se desvanece antes de la BottomNav en vez de cortarse en seco. Mide lo mismo
  // que el espacio final, así que al desplazar hasta el final no tapa nada. En la altura mínima no se ve, para no
  // aclarar peek.
  const fadeStyle: ViewStyle = {
    position: 'absolute',
    left: 0,
    right: 0,
    bottom: bottomInset,
    height: contentBottomGap,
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
          // Termina encima de la BottomNav: debajo solo queda el fondo del panel.
          style={{ flex: 1, marginBottom: bottomInset }}
          contentContainerStyle={contentStyle}
          showsVerticalScrollIndicator={false}
          keyboardShouldPersistTaps="handled"
        >
          {banner ? (
            <Animated.View
              style={[{ overflow: 'hidden' }, bannerStyle]}
              pointerEvents={isBannerHidden ? 'none' : 'auto'}
              accessibilityElementsHidden={isBannerHidden}
              importantForAccessibility={isBannerHidden ? 'no-hide-descendants' : 'auto'}
            >
              {/* Absoluto: mide su alto natural aunque el contenedor esté cerrado. */}
              <View
                style={{ position: 'absolute', top: 0, left: 0, right: 0, paddingBottom: BANNER_GAP }}
                onLayout={({ nativeEvent }) => setBannerHeight(nativeEvent.layout.height)}
              >
                {banner}
              </View>
            </Animated.View>
          ) : null}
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
        <Animated.View pointerEvents="none" style={[fadeStyle, { opacity: contentOpacity }]}>
          <LinearGradient colors={[`${colors.bg.surface}00`, colors.bg.surface]} style={{ flex: 1 }} />
        </Animated.View>
      </View>
    </Animated.View>
  );
}
