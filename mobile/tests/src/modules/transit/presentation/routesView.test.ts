import { SAMPLE_ROUTE_FILTERS } from '@modules/transit/infrastructure/sampleRouteFilters';
import { getInitialRoutesView } from '@modules/transit/presentation/routesView';

describe('getInitialRoutesView', () => {
  it('desde el buscador del mapa, sin filtros, abre "Para ti"', () => {
    expect(getInitialRoutesView(undefined)).toBe('for-you');
  });

  it('si llega con filtros, abre "Todas activas"', () => {
    expect(getInitialRoutesView(SAMPLE_ROUTE_FILTERS)).toBe('all');
  });
});
