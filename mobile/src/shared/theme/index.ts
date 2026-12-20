// API pública del tema: lo demás se importa desde '@shared/theme'.
export { ThemeProvider, useTheme } from './ThemeProvider';
export type { Theme, ThemeMode } from './ThemeProvider';
export { lightColors, darkColors } from './colors';
export type { ColorTokens } from './colors';
export { typography, fontFamily } from './typography';
export type { TextStyleToken, TypographyVariant } from './typography';
export { spacing } from './spacing';
export type { SpacingToken } from './spacing';
export { radius } from './radius';
export type { RadiusToken } from './radius';
export { elevation } from './elevation';
export type { ElevationToken } from './elevation';
export { useLayout, getScreenShape } from './layout';
export type { Layout, ScreenShape } from './layout';
