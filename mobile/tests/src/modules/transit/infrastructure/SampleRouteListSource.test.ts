import { SampleRouteListSource } from '@modules/transit/infrastructure/SampleRouteListSource';

describe('SampleRouteListSource', () => {
  it('da las 2 rutas del Figma, en su orden', async () => {
    const routes = await new SampleRouteListSource().listInService();
    expect(routes).toMatchObject([
      {
        line: 'N', lineCode: 'N1', name: 'Ruta Norte', origin: 'Carcelén', destination: 'UCE · Ciudadela',
        status: 'on-time', etaMinutes: 6, departureTime: '06:30', seatsTaken: 18, seatsTotal: 30, busNumber: '12',
      },
      {
        line: 'S', lineCode: 'S1', name: 'Ruta Sur', origin: 'Quitumbe', destination: 'UCE · Ciudadela',
        status: 'on-time', etaMinutes: 14, departureTime: '06:15', seatsTaken: 7, seatsTotal: 30, busNumber: '7',
      },
    ]);
    expect(new Set(routes.map(({ id }) => id)).size).toBe(routes.length);
  });
});
