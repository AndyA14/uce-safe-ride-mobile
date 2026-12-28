// Pieza interna de las plantillas: el contenido con scroll se desvanece antes de la BottomNav en vez de cortarse
// en seco. No está en el Figma. No se exporta en index.ts: solo la usan BottomSheet y DashboardTemplate.
import { LinearGradient } from 'expo-linear-gradient';
import { Animated, type ViewStyle } from 'react-native';

type ScrollFadeProps = {
  /** Fondo sobre el que se desplaza el contenido, en formato #RRGGBB. */
  color: string;
  /** Igual al espacio final del contenido: así, al desplazar hasta el final, no tapa nada. */
  height: number;
  /** Distancia del borde inferior del contenedor al final del scroll. Por defecto 0. */
  bottom?: number;
  /** Por defecto 1. */
  opacity?: ViewStyle['opacity'] | Animated.AnimatedInterpolation<number>;
};

export function ScrollFade({ color, height, bottom = 0, opacity = 1 }: ScrollFadeProps) {
  return (
    <Animated.View pointerEvents="none" style={{ position: 'absolute', left: 0, right: 0, bottom, height, opacity }}>
      <LinearGradient colors={[`${color}00`, color]} style={{ flex: 1 }} />
    </Animated.View>
  );
}
