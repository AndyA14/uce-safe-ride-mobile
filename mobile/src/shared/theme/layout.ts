import { useWindowDimensions } from 'react-native';

// Forma de la pantalla según su proporción ancho/alto.
// Vertical (9:16 = 0,56), cuadrada (1:1 = 1) y horizontal (16:9 = 1,78).
export type ScreenShape = 'portrait' | 'square' | 'landscape';

// Límites de la proporción: menos de 0,8 es vertical y más de 1,25 es horizontal.
const PORTRAIT_MAX_RATIO = 0.8;
const LANDSCAPE_MIN_RATIO = 1.25;

export function getScreenShape(width: number, height: number): ScreenShape {
  const ratio = height > 0 ? width / height : 0;
  if (ratio < PORTRAIT_MAX_RATIO) return 'portrait';
  if (ratio > LANDSCAPE_MIN_RATIO) return 'landscape';
  return 'square';
}

export type Layout = {
  width: number;
  height: number;
  shape: ScreenShape;
  isPortrait: boolean;
  isSquare: boolean;
  isLandscape: boolean;
};

// Tamaño de la ventana y su forma. Se actualiza solo al girar el teléfono o al cambiar el tamaño de la ventana.
export function useLayout(): Layout {
  const { width, height } = useWindowDimensions();
  const shape = getScreenShape(width, height);
  return {
    width,
    height,
    shape,
    isPortrait: shape === 'portrait',
    isSquare: shape === 'square',
    isLandscape: shape === 'landscape',
  };
}
