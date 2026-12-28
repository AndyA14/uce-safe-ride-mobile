import {
  formatArrivalDetail,
  formatBusTitle,
  formatDistanceKm,
  formatUpdatedAgo,
} from '@modules/tracking/presentation/liveTripFormat';

describe('textos del panel de llegada', () => {
  it('la distancia va en km, con un decimal y coma', () => {
    expect(formatDistanceKm(1800)).toBe('1,8 km');
    expect(formatDistanceKm(12_000)).toBe('12,0 km');
    expect(formatDistanceKm(-3)).toBe('0,0 km');
  });

  it('los segundos desde la última posición son 1 como mínimo', () => {
    expect(formatUpdatedAgo(10_000, 11_000)).toBe('actualizado hace 1 s');
    expect(formatUpdatedAgo(10_000, 14_900)).toBe('actualizado hace 4 s');
    expect(formatUpdatedAgo(10_000, 10_200)).toBe('actualizado hace 1 s');
    expect(formatUpdatedAgo(10_000, 9_000)).toBe('actualizado hace 1 s');
  });

  it('arma los textos del Figma', () => {
    const route = { line: 'N' as const, label: 'N1', destination: 'UCE', path: [] };
    expect(formatBusTitle({ busNumber: '12', route })).toBe('Bus 12 · hacia UCE');
    const arrival = { stopName: 'La Prensa', etaMinutes: 6, time: '06:42', distanceMeters: 1800, progress: 0.7 };
    expect(formatArrivalDetail(arrival, 0, 1000)).toBe('06:42 · a 1,8 km · actualizado hace 1 s');
  });
});
