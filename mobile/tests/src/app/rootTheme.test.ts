import { getStatusBarStyle, getThemeMode } from '@app/rootTheme';

describe('getThemeMode', () => {
  it('con el teléfono en oscuro usa el modo oscuro', () => {
    expect(getThemeMode('dark')).toBe('dark');
  });

  it('con el teléfono en claro usa el modo claro', () => {
    expect(getThemeMode('light')).toBe('light');
  });

  it('sin preferencia o con un valor desconocido usa el modo claro', () => {
    expect(getThemeMode(null)).toBe('light');
    expect(getThemeMode(undefined)).toBe('light');
    expect(getThemeMode('unspecified')).toBe('light');
  });
});

describe('getStatusBarStyle', () => {
  it('en oscuro la barra de estado es clara', () => {
    expect(getStatusBarStyle('dark')).toBe('light');
  });

  it('en claro la barra de estado es oscura', () => {
    expect(getStatusBarStyle('light')).toBe('dark');
  });
});
