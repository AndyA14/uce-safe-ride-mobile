import { formatApplyLabel, formatFaculty } from '@modules/transit/presentation/routeFilterFormat';

describe('formatApplyLabel', () => {
  it.each([
    [2, 'Ver 2 rutas que coinciden'],
    [1, 'Ver 1 ruta que coincide'],
    [0, 'No hay rutas que coincidan'],
    [undefined, 'Ver rutas que coinciden'],
  ])('con %p', (count, label) => {
    expect(formatApplyLabel(count)).toBe(label);
  });
});

describe('formatFaculty', () => {
  it('abrevia como en el Figma y deja igual lo que no empieza con Facultad', () => {
    expect(formatFaculty('Facultad de Ingeniería')).toBe('Fac. de Ingeniería');
    expect(formatFaculty('Ingeniería')).toBe('Ingeniería');
  });
});
