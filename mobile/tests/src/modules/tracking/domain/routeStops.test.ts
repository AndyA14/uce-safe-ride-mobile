import type { LiveStopState } from '@modules/tracking/domain/liveTrip';
import { getApproachCoordinates, reverseDirection, type RouteStop } from '@modules/tracking/domain/routeStops';

const createStop = (id: string, time: string, state: LiveStopState, isMine = false): RouteStop => ({
  id,
  name: `Parada ${id}`,
  time,
  state,
  isMine,
  waitingCount: isMine ? 4 : undefined,
});
const STOPS = [createStop('a', '06:22', 'done'), createStop('b', '06:42', 'current', true), createStop('c', '06:55', 'last')];

describe('reverseDirection', () => {
  it('invierte las paradas y conserva los minutos entre ellas', () => {
    const { departureTime, stops } = reverseDirection(STOPS, '17:30');
    expect(departureTime).toBe('17:30');
    expect(stops.map(({ id, time }) => [id, time])).toEqual([['c', '17:30'], ['b', '17:43'], ['a', '18:03']]);
  });

  it('sin bus en curso: ninguna hecha ni actual, nadie esperando, y conserva la del estudiante', () => {
    const { stops } = reverseDirection(STOPS, '17:30');
    expect(stops.map(({ state }) => state)).toEqual(['next', 'next', 'last']);
    expect(stops.every(({ waitingCount }) => waitingCount === undefined)).toBe(true);
    expect(stops.filter(({ isMine }) => isMine).map(({ id }) => id)).toEqual(['b']);
  });

  it('no cambia la lista original, pasa de medianoche y acepta una lista vacía', () => {
    expect(reverseDirection(STOPS, '23:50').stops.map(({ time }) => time)).toEqual(['23:50', '00:03', '00:23']);
    expect(STOPS[0].id).toBe('a');
    expect(reverseDirection([], '17:30').stops).toEqual([]);
  });
});

describe('getApproachCoordinates', () => {
  const build = (states: LiveStopState[], mine: number) =>
    states.map((state, index) => ({ state, isMine: index === mine, coordinate: { latitude: index, longitude: 0 } }));
  const getLatitudes = (states: LiveStopState[], mine: number) =>
    getApproachCoordinates(build(states, mine)).map(({ latitude }) => latitude);

  it('de la última parada hecha a la del estudiante', () => {
    expect(getLatitudes(['done', 'done', 'current', 'last'], 2)).toEqual([1, 2]);
    expect(getLatitudes(['done', 'current', 'next', 'last'], 2)).toEqual([0, 1, 2]);
  });

  it('no cambia cuando el bus llega a la del estudiante', () => {
    expect(getLatitudes(['done', 'done', 'done', 'last'], 2)).toEqual([1, 2]);
  });

  it('sin parada del estudiante, todas', () => {
    expect(getLatitudes(['done', 'current', 'last'], -1)).toEqual([0, 1, 2]);
  });
});
