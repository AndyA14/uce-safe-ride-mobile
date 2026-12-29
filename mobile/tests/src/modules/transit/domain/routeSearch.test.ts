import { filterRoutes } from '@modules/transit/domain/routeSearch';

const NORTH = { name: 'Ruta Norte', lineCode: 'N1', origin: 'Carcelén', destination: 'UCE · Ciudadela' };
const SOUTH = { name: 'Ruta Sur', lineCode: 'S1', origin: 'Quitumbe', destination: 'UCE · Ciudadela' };
const ROUTES = [NORTH, SOUTH];

describe('filterRoutes', () => {
  it.each(['', '   '])('con la búsqueda vacía (%p) devuelve todas', (query) => {
    expect(filterRoutes(ROUTES, query)).toEqual(ROUTES);
  });

  it.each([
    ['nombre', 'norte', [NORTH]],
    ['código', 's1', [SOUTH]],
    ['origen', 'quitu', [SOUTH]],
    ['destino', 'ciudadela', ROUTES],
  ])('busca por %s', (_, query, expected) => {
    expect(filterRoutes(ROUTES, query)).toEqual(expected);
  });

  it('ignora acentos, mayúsculas y espacios de más, en los dos sentidos', () => {
    expect(filterRoutes(ROUTES, '  CARCELEN ')).toEqual([NORTH]);
    expect(filterRoutes(ROUTES, 'Súr')).toEqual([SOUTH]);
  });

  it('con varias palabras exige todas, aunque estén en datos distintos', () => {
    expect(filterRoutes(ROUTES, 'uce ciudadela')).toEqual(ROUTES);
    expect(filterRoutes(ROUTES, 'ruta n1')).toEqual([NORTH]);
    expect(filterRoutes(ROUTES, 'norte quitumbe')).toEqual([]);
  });

  it('sin coincidencias devuelve una lista vacía', () => {
    expect(filterRoutes(ROUTES, 'valle')).toEqual([]);
  });
});
