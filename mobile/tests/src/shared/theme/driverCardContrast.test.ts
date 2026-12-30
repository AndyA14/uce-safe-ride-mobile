import { darkColors, lightColors, type ColorTokens } from '@shared/theme/colors';

// Contraste WCAG 2.1 entre dos colores #RRGGBB.
const getChannels = (hex: string) => [1, 3, 5].map((index) => parseInt(hex.slice(index, index + 2), 16));
function getLuminance(channels: number[]): number {
  const [red, green, blue] = channels.map((channel) => {
    const value = channel / 255;
    return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}
/** `opacity`: la del texto sobre el fondo. */
function getContrast(text: string, background: string, opacity = 1): number {
  const back = getChannels(background);
  const front = getChannels(text).map((channel, index) => channel * opacity + back[index] * (1 - opacity));
  const [light, dark] = [getLuminance(front), getLuminance(back)].sort((a, b) => b - a);
  return (light + 0.05) / (dark + 0.05);
}
// El degradado y el brillo solo mezclan estos colores: el menor contraste está en uno de ellos.
const getMinContrast = (colors: ColorTokens, text: string, opacity?: number) =>
  Math.min(...Object.values(colors.driverCard).map((background) => getContrast(text, background, opacity)));

describe('colores de DriverCard', () => {
  it.each([
    ['claro', lightColors],
    ['oscuro', darkColors],
  ])('en %s, el texto llega a 4.5:1 (también el detalle, al 80 %%) y las estrellas a 3:1', (_, colors) => {
    expect(getMinContrast(colors, colors.text.onBrand)).toBeGreaterThanOrEqual(4.5);
    expect(getMinContrast(colors, colors.text.onBrand, 0.8)).toBeGreaterThanOrEqual(4.5);
    expect(getMinContrast(colors, colors.status.warning)).toBeGreaterThanOrEqual(3);
  });

  it('en claro son los del Figma: los mismos de la marca', () => {
    const { brand, bg, driverCard } = lightColors;
    expect(driverCard).toEqual({ start: brand.deep, middle: brand.primary, end: brand.mid, glow: bg.onBrand1 });
  });
});
