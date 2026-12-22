import { getScreenShape } from '@shared/theme/layout';

describe('getScreenShape', () => {
  it.each([
    [900, 1600, 'portrait'],
    [800, 1000, 'square'],
    [1000, 1000, 'square'],
    [1250, 1000, 'square'],
    [1600, 900, 'landscape'],
  ] as const)('clasifica %i × %i como %s', (width, height, expected) => {
    expect(getScreenShape(width, height)).toBe(expected);
  });
});
