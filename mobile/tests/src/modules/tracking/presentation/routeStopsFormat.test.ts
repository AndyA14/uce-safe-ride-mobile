import { buildSampleLiveTrip, SAMPLE_START_METERS } from '@modules/tracking/infrastructure/sampleLiveTrip';
import { buildSampleRouteStops } from '@modules/tracking/infrastructure/SampleRouteStopsSource';
import {
  formatLiveBus,
  formatStopsTitle,
  formatWaitingDetail,
  getDirectionLabels,
} from '@modules/tracking/presentation/routeStopsFormat';

const routeStops = buildSampleRouteStops(buildSampleLiveTrip(SAMPLE_START_METERS, 0));

describe('formatStopsTitle', () => {
  it('cuenta las paradas que hay, no las 12 del Figma', () => {
    expect(formatStopsTitle(routeStops)).toBe('Ruta Norte · 8 paradas');
  });

  it('con una sola, en singular', () => {
    const toCampus = { departureTime: '06:30', stops: routeStops.toCampus.stops.slice(0, 1) };
    expect(formatStopsTitle({ routeName: 'Ruta Sur', toCampus })).toBe('Ruta Sur · 1 parada');
  });
});

describe('getDirectionLabels', () => {
  it('los textos del Figma', () => {
    expect(getDirectionLabels(routeStops)).toEqual({
      toCampus: 'Hacia la UCE · 06:30',
      fromCampus: 'Desde la UCE · 17:30',
    });
  });
});

describe('formatWaitingDetail', () => {
  it('solo la parada actual lleva detalle', () => {
    expect(routeStops.toCampus.stops.map(formatWaitingDetail).filter(Boolean)).toEqual(['Tu parada · 4 esperando']);
    expect(routeStops.fromCampus.stops.map(formatWaitingDetail).filter(Boolean)).toEqual([]);
  });

  it('se salta lo que no se sabe', () => {
    expect(formatWaitingDetail({ state: 'current', isMine: true })).toBe('Tu parada');
    expect(formatWaitingDetail({ state: 'current', isMine: false, waitingCount: 2 })).toBe('2 esperando');
    expect(formatWaitingDetail({ state: 'current', isMine: false })).toBeUndefined();
  });
});

describe('formatLiveBus', () => {
  it('el texto de la insignia', () => {
    expect(formatLiveBus(routeStops.trip.busNumber)).toBe('Bus 12 en vivo');
  });
});
