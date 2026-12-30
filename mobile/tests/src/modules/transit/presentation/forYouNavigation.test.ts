import { SAMPLE_FOR_YOU_ROUTES } from '@modules/transit/infrastructure/SampleForYouRoutesSource';
import { getForYouDestination } from '@modules/transit/presentation/forYouNavigation';

describe('getForYouDestination', () => {
  it('con los datos del Figma: Ruta Norte abre Paradas; Sur y Valles, el detalle', () => {
    const { mostUsed, recommended } = SAMPLE_FOR_YOU_ROUTES;
    expect([
      ...mostUsed.map(({ name }, index) => [name, getForYouDestination({ section: 'mostUsed', index })]),
      [recommended?.name, getForYouDestination({ section: 'recommended' })],
    ]).toEqual([
      ['Ruta Norte', 'stops'],
      ['Ruta Sur', 'detail'],
      ['Ruta Valles', 'detail'],
    ]);
  });
});
