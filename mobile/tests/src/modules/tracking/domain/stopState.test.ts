import { getStopStates } from '@modules/tracking/domain/stopState';

const STOPS = [0, 100, 200, 300, 400];

describe('getStopStates', () => {
  it('la siguiente parada del bus es current, y las de después next y last', () => {
    expect(getStopStates(STOPS, 150)).toEqual(['done', 'done', 'current', 'next', 'last']);
    expect(getStopStates(STOPS, 50)).toEqual(['done', 'current', 'next', 'next', 'last']);
  });

  it('justo al llegar, la parada pasa a done', () => {
    expect(getStopStates(STOPS, 200)).toEqual(['done', 'done', 'done', 'current', 'last']);
  });

  it('el final de la ruta es last hasta que el bus llega', () => {
    expect(getStopStates(STOPS, 350)).toEqual(['done', 'done', 'done', 'done', 'last']);
    expect(getStopStates(STOPS, 400)).toEqual(['done', 'done', 'done', 'done', 'done']);
  });

  it('sin paradas no hay estados', () => {
    expect(getStopStates([], 10)).toEqual([]);
  });
});
