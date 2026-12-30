import type { RouteBus } from '@modules/tracking/domain/routeBuses';
import {
  formatBusDescription,
  formatBusesTitle,
  formatBusName,
  getBusDirectionLabels,
  getBusLabel,
} from '@modules/tracking/presentation/routeBusesFormat';

const BUS: RouteBus = {
  busNumber: '12',
  driverName: 'Carlos Patiño',
  seatsTaken: 18,
  seatsTotal: 30,
  situation: { kind: 'onRoute', etaMinutes: 6 },
};

describe('textos de Buses de la ruta', () => {
  it('título y sentidos', () => {
    expect(formatBusesTitle({ routeName: 'Ruta Norte' })).toBe('Ruta Norte · buses');
    expect(getBusDirectionLabels({ campusName: 'UCE' })).toEqual({
      toCampus: 'Ida · hacia la UCE',
      fromCampus: 'Vuelta · desde la UCE',
    });
  });

  it('un bus programado muestra su hora en el título y su conductor debajo', () => {
    const bus: RouteBus = { ...BUS, seatsTaken: 29, situation: { kind: 'scheduled', departureTime: '07:10' } };
    expect(formatBusName(bus)).toBe('Bus 12 · sale 07:10');
    expect(formatBusDescription(bus)).toBe('1 asiento libre · Conduce Carlos Patiño');
  });

  it('para el lector de pantalla incluye el estado, si lo hay', () => {
    expect(getBusLabel(BUS, 'onRoute')).toBe(
      'Bus 12 · Carlos Patiño, En ruta, Llega a tu parada en 6 min · 18/30 asientos',
    );
    expect(getBusLabel(BUS, undefined)).toBe('Bus 12 · Carlos Patiño, Llega a tu parada en 6 min · 18/30 asientos');
  });
});
