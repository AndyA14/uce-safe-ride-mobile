import { SAMPLE_ROUTES } from '@modules/transit/infrastructure/SampleRouteListSource';
import { formatRoutesOverline, getNoResultsTexts } from '@modules/transit/presentation/routeListFormat';

describe('formatRoutesOverline', () => {
  it('los datos de ejemplo dan el texto del Figma', () => {
    expect(formatRoutesOverline(SAMPLE_ROUTES.length)).toBe('Rutas UCE · 2 en servicio');
  });

  it('con cero muestra la cantidad; sin datos, no', () => {
    expect(formatRoutesOverline(0)).toBe('Rutas UCE · 0 en servicio');
    expect(formatRoutesOverline()).toBe('Rutas UCE');
  });
});

describe('getNoResultsTexts', () => {
  it('repite lo buscado sin espacios a los lados', () => {
    expect(getNoResultsTexts(' valle ').message).toContain('«valle»');
  });
});
