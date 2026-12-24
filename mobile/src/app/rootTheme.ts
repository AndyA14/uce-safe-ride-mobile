// Modo del tema y estilo de la barra de estado para la raíz de la app.
// Lógica pura, sin React Native, para poder probarla con Jest (ThemeMode solo es un tipo).
import type { ThemeMode } from '@shared/theme';

// Misma regla que ThemeProvider: oscuro solo si el teléfono está en oscuro; si no, claro.
// La raíz lo necesita fuera de ThemeProvider, mientras las fuentes cargan.
export function getThemeMode(scheme: string | null | undefined): ThemeMode {
  return scheme === 'dark' ? 'dark' : 'light';
}

// Texto e íconos de la barra de estado: claros sobre el fondo oscuro y oscuros sobre el claro.
export function getStatusBarStyle(mode: ThemeMode): 'light' | 'dark' {
  return mode === 'dark' ? 'light' : 'dark';
}
