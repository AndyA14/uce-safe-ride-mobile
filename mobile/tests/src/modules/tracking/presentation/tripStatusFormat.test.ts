import {
  getBusStatusBadge,
  getCurrentBusBadge,
  getTripStatusBadge,
} from '@modules/tracking/presentation/tripStatusFormat';

describe('getTripStatusBadge', () => {
  it.each([
    ['inProgress', 'En curso', 'success'],
    ['scheduled', 'Programado', 'info'],
    ['completed', 'Finalizado', 'neutral'],
    ['cancelled', 'Cancelado', 'danger'],
  ] as const)('%s: "%s" en tono %s', (status, label, tone) => {
    expect(getTripStatusBadge(status)).toEqual({ label, tone });
  });
});

describe('getBusStatusBadge', () => {
  it.each([
    ['onRoute', 'En ruta', 'success'],
    ['departing', 'Por salir', 'info'],
    ['full', 'Lleno', 'warning'],
    ['almostFull', 'Casi lleno', 'warning'],
    ['atCampus', 'En la UCE', 'info'],
  ] as const)('%s: "%s" en tono %s', (status, label, tone) => {
    expect(getBusStatusBadge(status)).toEqual({ label, tone });
  });
});

describe('getCurrentBusBadge', () => {
  it('muestra el estado del bus y, si no hay, el del viaje', () => {
    expect(getCurrentBusBadge({ busStatus: 'onRoute', tripStatus: 'inProgress' }).label).toBe('En ruta');
    expect(getCurrentBusBadge({ busStatus: null, tripStatus: 'scheduled' }).label).toBe('Programado');
  });
});
