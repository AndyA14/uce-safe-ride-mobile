import { getKunturSize, getKunturSource } from '@shared/ui/atoms/KunturAvatar';

// Las funciones probadas no usan el tema. Se simula para no cargar expo-font
// (pide expo-asset, que Jest no encuentra).
jest.mock('@shared/theme', () => ({ useTheme: jest.fn() }));

// Rutas relativas a este archivo: mismas imágenes que usa el componente.
const EXPECTED = {
  neutral: {
    light: require('../../../../../assets/kuntur/kuntur-neutral-claro.png'),
    dark: require('../../../../../assets/kuntur/kuntur-neutral-oscuro.png'),
  },
  pensando: {
    light: require('../../../../../assets/kuntur/kuntur-pensando-claro.png'),
    dark: require('../../../../../assets/kuntur/kuntur-pensando-oscuro.png'),
  },
  alerta: {
    light: require('../../../../../assets/kuntur/kuntur-alerta-claro.png'),
    dark: require('../../../../../assets/kuntur/kuntur-alerta-oscuro.png'),
  },
};

describe('getKunturSource', () => {
  it.each([
    ['neutral', 'light'],
    ['neutral', 'dark'],
    ['pensando', 'light'],
    ['pensando', 'dark'],
    ['alerta', 'light'],
    ['alerta', 'dark'],
  ] as const)('elige la imagen de %s en modo %s', (state, mode) => {
    expect(getKunturSource(state, mode)).toBe(EXPECTED[state][mode]);
  });
});

describe('getKunturSize', () => {
  it.each([
    [10, 32],
    [32, 32],
    [48, 48],
  ])('con size %i dibuja %i px', (size, expected) => {
    expect(getKunturSize(size)).toBe(expected);
  });
});
