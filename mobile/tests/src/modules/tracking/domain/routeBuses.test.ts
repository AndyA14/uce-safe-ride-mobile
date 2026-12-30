import {
  getBusDestination,
  getBusStatus,
  getFreeSeats,
  type BusSituation,
  type RouteBus,
} from '@modules/tracking/domain/routeBuses';

const bus = (situation: BusSituation, seatsTaken = 0): RouteBus => ({
  busNumber: '1',
  driverName: 'Ana',
  seatsTaken,
  seatsTotal: 30,
  situation,
});

describe('getFreeSeats', () => {
  it('resta los ocupados y no baja de 0', () => {
    expect(getFreeSeats({ seatsTaken: 18, seatsTotal: 30 })).toBe(12);
    expect(getFreeSeats({ seatsTaken: 31, seatsTotal: 30 })).toBe(0);
  });
});

describe('getBusStatus', () => {
  it('en camino y por salir', () => {
    expect(getBusStatus(bus({ kind: 'onRoute', etaMinutes: 6 }))).toBe('onRoute');
    expect(getBusStatus(bus({ kind: 'departing', from: 'Carcelén', departure: { inMinutes: 12 } }))).toBe('departing');
  });

  it('detenido: lleno solo si no quedan asientos', () => {
    expect(getBusStatus(bus({ kind: 'parked', place: 'la UCE' }, 30))).toBe('full');
    expect(getBusStatus(bus({ kind: 'parked', place: 'la UCE' }, 29))).toBeUndefined();
  });

  it('programado: ninguno', () => {
    expect(getBusStatus(bus({ kind: 'scheduled', departureTime: '07:10' }))).toBeUndefined();
  });
});

describe('getBusDestination', () => {
  it('un bus programado abre el detalle de la ruta; los demás, a su conductor', () => {
    expect(getBusDestination(bus({ kind: 'scheduled', departureTime: '07:10' }))).toBe('routeDetail');
    expect(getBusDestination(bus({ kind: 'parked', place: 'la UCE' }))).toBe('driver');
    expect(getBusDestination(bus({ kind: 'onRoute', etaMinutes: 6 }))).toBe('driver');
  });
});
