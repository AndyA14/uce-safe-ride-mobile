import { SampleForYouRoutesSource } from '@modules/transit/infrastructure/SampleForYouRoutesSource';
import { SAMPLE_ROUTES } from '@modules/transit/infrastructure/SampleRouteListSource';

describe('SampleForYouRoutesSource', () => {
  it('da las 2 rutas más usadas del Figma, en su orden', async () => {
    const { mostUsed } = await new SampleForYouRoutesSource().getForYou();
    expect(mostUsed).toMatchObject([
      { line: 'N', lineCode: 'N1', name: 'Ruta Norte', isFavorite: true, nextBusMinutes: 6 },
      { line: 'S', lineCode: 'S1', name: 'Ruta Sur', isFavorite: true, nextBusMinutes: 14 },
    ]);
  });

  it('las más usadas son las mismas rutas de "Todas activas"', async () => {
    const { mostUsed } = await new SampleForYouRoutesSource().getForYou();
    const pick = ({ id, line, lineCode, name }: { id: string; line: string; lineCode: string; name: string }) => [
      id, line, lineCode, name,
    ];
    expect(mostUsed.map(pick)).toEqual(SAMPLE_ROUTES.map(pick));
    expect(mostUsed.map(({ nextBusMinutes }) => nextBusMinutes)).toEqual(SAMPLE_ROUTES.map(({ etaMinutes }) => etaMinutes));
  });

  it('recomienda la Ruta Valles del Figma', async () => {
    const { recommended } = await new SampleForYouRoutesSource().getForYou();
    expect(recommended).toMatchObject({
      line: 'V', lineCode: 'V1', name: 'Ruta Valles', origin: 'Cumbayá', destination: 'UCE · Ciudadela',
      reasonText: '8 Min menos', etaMinutes: 9, departureTime: '06:45', seatsFree: 12, seatsTotal: 30, busNumber: '4',
    });
  });
});
