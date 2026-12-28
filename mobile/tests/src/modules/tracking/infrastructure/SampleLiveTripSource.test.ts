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

  it('tiene 4 paradas y solo La Prensa es la del estudiante', () => {
    expect(last().stops.map(({ state }) => state)).toEqual(['done', 'done', 'pending', 'pending']);
    expect(last().stops.filter(({ isMine }) => isMine).map(({ name }) => name)).toEqual(['La Prensa']);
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

  it('deja de avisar al llamar a la función devuelta', () => {
    stop();
    jest.advanceTimersByTime(5_000);
    expect(trips).toHaveLength(1);
  });
});
