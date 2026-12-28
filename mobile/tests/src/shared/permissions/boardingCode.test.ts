import { isBoardingCode } from '@shared/permissions/boardingCode';

describe('isBoardingCode', () => {
  it.each(['123456', '482 913', '000000'])('accepts six digits: %s', (code) => {
    expect(isBoardingCode(code)).toBe(true);
  });

  it.each(['', '12345', '1234567', 'ABCDEF', '12-3456', '1234567890'])('rejects an invalid format: %s', (code) => {
    expect(isBoardingCode(code)).toBe(false);
  });
});
