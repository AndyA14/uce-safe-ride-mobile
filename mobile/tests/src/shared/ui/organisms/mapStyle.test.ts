import { darkColors, lightColors } from '@shared/theme/colors';
import { buildMapStyle } from '@shared/ui/organisms/mapStyle';

type Styler = { color?: string; visibility?: string };

// Junta los stylers de las reglas con ese featureType y elementType exactos.
function getStyle(style: ReturnType<typeof buildMapStyle>, featureType?: string, elementType?: string): Styler {
  const rules = style.filter((rule) => rule.featureType === featureType && rule.elementType === elementType);
  return Object.assign({}, ...rules.flatMap((rule) => rule.stylers));
}

describe.each([
  ['claro', lightColors.map],
  ['oscuro', darkColors.map],
])('buildMapStyle en modo %s', (_mode, colors) => {
  const style = buildMapStyle(colors);

  it('usa cada color del tema en su lugar', () => {
    expect(getStyle(style, undefined, 'geometry').color).toBe(colors.land);
    expect(getStyle(style, 'landscape.man_made', 'geometry').color).toBe(colors.block);
    expect(getStyle(style, 'road', 'geometry').color).toBe(colors.road);
    expect(getStyle(style, 'road.arterial', 'geometry').color).toBe(colors.roadMajor);
    expect(getStyle(style, 'road.highway', 'geometry').color).toBe(colors.roadMajor);
    expect(getStyle(style, 'water', 'geometry').color).toBe(colors.water);
    expect(getStyle(style, undefined, 'labels.text.fill').color).toBe(colors.label);
  });

  it('oculta los puntos de interés, el transporte y los íconos', () => {
    expect(getStyle(style, 'poi')).toEqual({ visibility: 'off' });
    expect(getStyle(style, 'transit')).toEqual({ visibility: 'off' });
    expect(getStyle(style, undefined, 'labels.icon')).toEqual({ visibility: 'off' });
  });

  it('de los puntos de interés solo muestra la superficie de parques y centros educativos', () => {
    expect(getStyle(style, 'poi.park', 'geometry')).toEqual({ visibility: 'on', color: colors.park });
    expect(getStyle(style, 'poi.school', 'geometry')).toEqual({ visibility: 'on', color: colors.school });
  });

  it('las reglas generales van antes que las particulares, porque gana la última', () => {
    const features = style.map((rule) => rule.featureType);
    expect(features.indexOf('poi')).toBeLessThan(features.indexOf('poi.park'));
    expect(features.indexOf('poi')).toBeLessThan(features.indexOf('poi.school'));
    expect(features.indexOf('road')).toBeLessThan(features.indexOf('road.arterial'));
    expect(features.indexOf('road')).toBeLessThan(features.indexOf('road.highway'));
  });
});
