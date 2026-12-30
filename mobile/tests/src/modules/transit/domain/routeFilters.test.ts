import {
  applyRouteFilters,
  getDepartureSlot,
  type RouteFilters,
} from '@modules/transit/domain/routeFilters';
import type { RouteSummary } from '@modules/transit/domain/routeSummary';
import { SAMPLE_ROUTE_FILTERS } from '@modules/transit/infrastructure/sampleRouteFilters';
import { SAMPLE_ROUTES } from '@modules/transit/infrastructure/SampleRouteListSource';

const FACULTY = 'Facultad de Ingeniería';
const [NORTH, SOUTH] = SAMPLE_ROUTES;

// Sin restricciones, salvo el sentido, que siempre filtra.
const OPEN: RouteFilters = {
  origin: '', destination: '', direction: 'to-campus', slot: null,
  onlyFreeSeats: false, onlyAccessible: false, onlyMyFaculty: false,
};

const apply = (changes: Partial<RouteFilters>, routes: RouteSummary[] = SAMPLE_ROUTES) =>
  applyRouteFilters(routes, { ...OPEN, ...changes }, FACULTY);

describe('getDepartureSlot', () => {
  it.each([
    ['00:00', 'morning'],
    ['06:30', 'morning'],
    ['11:59', 'morning'],
    ['12:00', 'afternoon'],
    ['18:59', 'afternoon'],
    ['19:00', 'evening'],
    ['23:59', 'evening'],
  ])('%s es %s', (time, slot) => {
    expect(getDepartureSlot(time)).toBe(slot);
  });
});

describe('applyRouteFilters', () => {
  it('con los valores iniciales solo coincide la ruta que sale de Carcelén', () => {
    expect(applyRouteFilters(SAMPLE_ROUTES, SAMPLE_ROUTE_FILTERS, FACULTY)).toEqual([NORTH]);
  });

  it('con los iniciales y sin origen coinciden las 2, como en el Figma', () => {
    expect(applyRouteFilters(SAMPLE_ROUTES, { ...SAMPLE_ROUTE_FILTERS, origin: '' }, FACULTY)).toEqual(SAMPLE_ROUTES);
  });

  it('sin restricciones deja todas, en su orden', () => {
    expect(apply({})).toEqual(SAMPLE_ROUTES);
  });

  it('origen: texto parcial, sin acentos ni mayúsculas, e ignora lo que va después de la coma', () => {
    expect(apply({ origin: ' QUITÚ ' })).toEqual([SOUTH]);
    expect(apply({ origin: 'carcelen, Quito' })).toEqual([NORTH]);
    expect(apply({ origin: 'Cumbayá' })).toEqual([]);
  });

  it('destino: por el nombre de la parada o por una facultad, pero no por el origen', () => {
    expect(apply({ destination: 'uce ciudadela' })).toEqual(SAMPLE_ROUTES);
    expect(apply({ destination: 'ingenieria' })).toEqual(SAMPLE_ROUTES);
    expect(apply({ destination: 'Facultad de Medicina' })).toEqual([]);
    expect(apply({ destination: 'Carcelén' })).toEqual([]);
  });

  it('sentido: en la vuelta, la facultad está en el origen', () => {
    const back: RouteSummary = {
      ...NORTH, direction: 'from-campus', origin: NORTH.destination, destination: NORTH.origin,
    };
    expect(apply({ direction: 'from-campus' })).toEqual([]);
    expect(apply({ direction: 'from-campus' }, [NORTH, back])).toEqual([back]);
    expect(apply({ direction: 'from-campus', origin: 'ingeniería', destination: 'carcelén' }, [back])).toEqual([back]);
    expect(apply({ direction: 'from-campus', destination: 'ingeniería' }, [back])).toEqual([]);
  });

  it('horario: la franja elegida o cualquiera', () => {
    const late = { ...SOUTH, departureTime: '19:15' };
    expect(apply({ slot: 'morning' }, [NORTH, late])).toEqual([NORTH]);
    expect(apply({ slot: 'evening' }, [NORTH, late])).toEqual([late]);
    expect(apply({ slot: null }, [NORTH, late])).toEqual([NORTH, late]);
  });

  it.each<[string, Partial<RouteFilters>, Partial<RouteSummary>]>([
    ['asientos libres', { onlyFreeSeats: true }, { seatsTaken: 30 }],
    ['accesible', { onlyAccessible: true }, { isAccessible: false }],
    ['mi facultad', { onlyMyFaculty: true }, { faculties: ['Facultad de Medicina'] }],
  ])('%s: encendido quita las que no cumplen; apagado, no', (_, filter, route) => {
    const failing = { ...SOUTH, ...route };
    expect(apply(filter, [NORTH, failing])).toEqual([NORTH]);
    expect(apply({}, [NORTH, failing])).toEqual([NORTH, failing]);
  });
});
