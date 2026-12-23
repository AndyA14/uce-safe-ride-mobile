// Átomo Kuntur/Avatar del Figma: la mascota Kuntur en un círculo con el anillo amarillo ya dibujado en la imagen.
// 3 estados (neutral, pensando, alerta) × 2 modos (claro, oscuro); el modo sigue al tema.
// Uso según el Figma: neutral en chat, perfil y notificaciones; pensando para "escribiendo…";
// alerta en zonas de riesgo y avisos de seguridad.
import { Image, type ImageSourcePropType } from 'react-native';

import { useTheme, type ThemeMode } from '@shared/theme';

export type KunturState = 'neutral' | 'pensando' | 'alerta';

export type KunturAvatarProps = {
  state: KunturState;
  /** Lado del círculo en px. Si es menor que 32, se usa 32. */
  size: number;
  /** Si se pasa, el lector de pantalla anuncia la mascota; si no, es decorativa. */
  accessibilityLabel?: string;
};

// Tamaño mínimo del Figma.
const MIN_SIZE = 32;

// Una imagen por estado y modo (480 × 480, esquinas transparentes).
// Rutas escritas completas: Metro no acepta require() con rutas dinámicas.
const SOURCES: Record<KunturState, Record<ThemeMode, ImageSourcePropType>> = {
  neutral: {
    light: require('../../../../assets/kuntur/kuntur-neutral-claro.png'),
    dark: require('../../../../assets/kuntur/kuntur-neutral-oscuro.png'),
  },
  pensando: {
    light: require('../../../../assets/kuntur/kuntur-pensando-claro.png'),
    dark: require('../../../../assets/kuntur/kuntur-pensando-oscuro.png'),
  },
  alerta: {
    light: require('../../../../assets/kuntur/kuntur-alerta-claro.png'),
    dark: require('../../../../assets/kuntur/kuntur-alerta-oscuro.png'),
  },
};

/** Imagen de Kuntur para un estado y un modo del tema (claro u oscuro). */
export function getKunturSource(state: KunturState, mode: ThemeMode): ImageSourcePropType {
  return SOURCES[state][mode];
}

/** Lado en px que se dibuja: nunca menor que el mínimo del Figma (32). */
export function getKunturSize(size: number): number {
  return Math.max(size, MIN_SIZE);
}

export function KunturAvatar({ state, size, accessibilityLabel }: KunturAvatarProps) {
  const { mode } = useTheme();
  const side = getKunturSize(size);

  // Decorativo por defecto: oculto para el lector de pantalla.
  const a11y = accessibilityLabel
    ? { accessible: true, accessibilityRole: 'image' as const, accessibilityLabel }
    : { accessibilityElementsHidden: true, importantForAccessibility: 'no-hide-descendants' as const };

  // La imagen ya es el círculo con su anillo: sin recorte ni borde extra.
  return <Image source={getKunturSource(state, mode)} style={{ width: side, height: side }} {...a11y} />;
}
