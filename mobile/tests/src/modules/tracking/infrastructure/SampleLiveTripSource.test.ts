import type { LiveTrip } from '@modules/tracking/domain/liveTrip';
import { SampleLiveTripSource } from '@modules/tracking/infrastructure/SampleLiveTripSource';

describe('SampleLiveTripSource', () => {
  let trips: LiveTrip[];
  let stop: () => void;
  const last = () => trips[trips.length - 1];

  beforeEach(() => {
    jest.useFakeTimers();
    trips = [];
    stop = new SampleLiveTripSource().watch((trip) => trips.push(trip));
  });

  afterEach(() => {
    stop();
    jest.useRealTimers();
  });

  it('empieza al instante con las cifras del Figma', () => {
    expect(trips).toHaveLength(1);
    expect(last()).toMatchObject({ busNumber: '12', route: { line: 'N', label: 'N1', destination: 'UCE' } });
    expect(last().arrival).toMatchObject({ stopName: 'La Prensa', etaMinutes: 6, time: '06:42' });
    expect(last().arrival.distanceMeters).toBeCloseTo(1800);
    expect(last().arrival.progress).toBeCloseTo(240 / 345, 4);
  });

  it('tiene las 5 paradas del Figma, y solo La Prensa es la del estudiante', () => {
    expect(last().stops.map(({ name, state, time }) => [name, state, time])).toEqual([
      ['Carcelén', 'done', '06:22'],
      ['Av. América y Mañosca', 'done', '06:31'],
      ['La Prensa', 'current', '06:42'],
      ['Av. Universitaria', 'next', '06:49'],
      ['UCE · Ciudadela', 'last', '06:55'],
    ]);
    expect(last().stops.filter(({ isMine }) => isMine).map(({ name }) => name)).toEqual(['La Prensa']);
  });

  it('el mapa muestra 4 paradas, sin Av. Universitaria', () => {
    expect(last().stops.filter(({ isOnMap }) => !isOnMap).map(({ name }) => name)).toEqual(['Av. Universitaria']);
  });

  it('mueve el bus cada segundo', () => {
    const start = last();
    jest.advanceTimersByTime(60_000);
    expect(trips).toHaveLength(61);
    expect(last().arrival.etaMinutes).toBe(5);
    expect(last().arrival.distanceMeters).toBeCloseTo(1500);
    expect(last().arrival.progress).toBeGreaterThan(start.arrival.progress);
    expect(last().bus.coordinate.latitude).toBeLessThan(start.bus.coordinate.latitude);
    expect(last().updatedAt - start.updatedAt).toBe(60_000);
  });

  it('llega a la parada en 6 minutos y vuelve a empezar', () => {
    // Un segundo de margen: por el redondeo de los metros puede faltar una fracción en el último paso.
    jest.advanceTimersByTime(361_000);
    expect(trips.some(({ arrival }) => arrival.etaMinutes === 0 && arrival.progress === 1)).toBe(true);
    jest.advanceTimersByTime(2_000);
    expect(last().arrival.etaMinutes).toBe(6);
  });

  it('dos pantallas con la misma fuente ven el mismo bus, aunque empiecen a escuchar en otro momento', () => {
    const source = new SampleLiveTripSource();
    let first: LiveTrip | undefined;
    let second: LiveTrip | undefined;
    const stopFirst = source.watch((trip) => (first = trip));
    jest.advanceTimersByTime(90_000);
    const stopSecond = source.watch((trip) => (second = trip));
    expect(second).toEqual(first);
    expect(second?.arrival.etaMinutes).toBe(5);
    stopFirst();
    stopSecond();
  });

  it('deja de avisar al llamar a la función devuelta', () => {
    stop();
    jest.advanceTimersByTime(5_000);
    expect(trips).toHaveLength(1);
  });
});
