import {
  formatArrivalDetail,
  formatBusTitle,
  formatDistanceKm,
  formatSecondsAgo,
  formatStopDetail,
  formatStopsTitle,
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

  it('el hero de inicio usa solo "hace N s"', () => {
    expect(formatSecondsAgo(10_000, 10_200)).toBe('hace 1 s');
    expect(formatSecondsAgo(10_000, 13_000)).toBe('hace 3 s');
  });

  it('arma los textos del Figma', () => {
    const route = { line: 'N' as const, label: 'N1', destination: 'UCE', path: [] };
    expect(formatBusTitle({ busNumber: '12', route })).toBe('Bus 12 · hacia UCE');
    const arrival = { stopName: 'La Prensa', etaMinutes: 6, time: '06:42', distanceMeters: 1800, progress: 0.7 };
    expect(formatArrivalDetail(arrival, 0, 1000)).toBe('06:42 · a 1,8 km · actualizado hace 1 s');
  });
});

describe('textos del panel de paradas', () => {
  it('cuenta las paradas', () => {
    expect(formatStopsTitle(5)).toBe('Recorrido · 5 paradas');
    expect(formatStopsTitle(1)).toBe('Recorrido · 1 parada');
  });

  it('el detalle depende del estado y de si es la parada del estudiante', () => {
    expect(formatStopDetail({ state: 'done', time: '06:22', isMine: false }, 6)).toBe('Pasó 06:22');
    expect(formatStopDetail({ state: 'current', time: '06:42', isMine: true }, 6)).toBe('Tu parada · en 6 min');
    expect(formatStopDetail({ state: 'next', time: '06:49', isMine: false }, 6)).toBe('Estimado');
    expect(formatStopDetail({ state: 'last', time: '06:55', isMine: false }, 6)).toBe('Llegada estimada');
  });

  it('tu parada se reconoce antes de ser la siguiente, y deja de esperarse cuando el bus pasa', () => {
    expect(formatStopDetail({ state: 'next', time: '06:42', isMine: true }, 9)).toBe('Tu parada · en 9 min');
    expect(formatStopDetail({ state: 'done', time: '06:42', isMine: true }, 0)).toBe('Pasó 06:42');
  });
});
