import { getScreenStateConfig } from '@shared/ui/organisms/screenStateConfig';

describe('getScreenStateConfig', () => {
  it.each([
    ['empty', 'ticket', 'primary'],
    ['error', 'triangle-alert', 'secondary'],
    ['offline', 'wifi-off', 'secondary'],
    ['location', 'locate-fixed', 'primary'],
  ] as const)('el estado %s usa el ícono %s y el botón %s', (state, icon, buttonVariant) => {
    expect(getScreenStateConfig(state)).toEqual({ icon, buttonVariant });
  });
});
