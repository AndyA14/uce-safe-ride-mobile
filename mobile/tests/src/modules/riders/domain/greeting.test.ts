import { getGreeting } from '@modules/riders/domain/greeting';

describe('getGreeting', () => {
  it.each([
    [0, 'Buenas noches'],
    [4, 'Buenas noches'],
    [5, 'Buenos días'],
    [11, 'Buenos días'],
    [12, 'Buenas tardes'],
    [18, 'Buenas tardes'],
    [19, 'Buenas noches'],
    [23, 'Buenas noches'],
  ])('a las %i h: %s', (hour, greeting) => {
    expect(getGreeting(hour)).toBe(greeting);
  });
});
