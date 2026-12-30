import { SAMPLE_FOR_YOU_ROUTES } from '@modules/transit/infrastructure/SampleForYouRoutesSource';
import { formatFreeSeats, formatUsage } from '@modules/transit/presentation/forYouFormat';

describe('textos de "Para ti"', () => {
  it('los datos de ejemplo dan los textos del Figma', () => {
    expect(SAMPLE_FOR_YOU_ROUTES.mostUsed.map(({ usage }) => formatUsage(usage))).toEqual([
      'Usada 14 veces este mes',
      'Usada 5 veces',
    ]);
    expect(SAMPLE_FOR_YOU_ROUTES.recommended && formatFreeSeats(SAMPLE_FOR_YOU_ROUTES.recommended)).toBe('12/30 libres');
  });

  it('usa "vez" en singular, con y sin el mes', () => {
    expect(formatUsage({ trips: 1, period: 'month' })).toBe('Usada 1 vez este mes');
    expect(formatUsage({ trips: 1, period: 'all-time' })).toBe('Usada 1 vez');
  });
});
