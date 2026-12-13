/**
 * Tema activo según el modo del sistema (claro u oscuro).
 * Los componentes usan `useTheme()` y nunca importan colores directamente.
 */
import { useColorScheme } from 'react-native';

import { colors, radius, space, touchTarget, typography, type ColorTokens } from './tokens';

/** Todo lo que un componente necesita para dibujarse. */
export interface Theme {
  /** true si el sistema está en modo oscuro. */
  dark: boolean;
  colors: ColorTokens;
  space: typeof space;
  radius: typeof radius;
  typography: typeof typography;
  touchTarget: number;
}

/** Devuelve el tema que corresponde al modo actual del sistema; se actualiza solo al cambiarlo. */
export function useTheme(): Theme {
  const dark = useColorScheme() === 'dark';
  return { dark, colors: dark ? colors.dark : colors.light, space, radius, typography, touchTarget };
}

export type { TypographyToken } from './tokens';
