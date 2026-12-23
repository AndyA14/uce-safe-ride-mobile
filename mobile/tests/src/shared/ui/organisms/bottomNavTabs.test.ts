import { getBottomNavTabs } from '@shared/ui/organisms/bottomNavTabs';

describe('getBottomNavTabs', () => {
  it.each([
    [
      'student',
      [
        { icon: 'house', label: 'Inicio' },
        { icon: 'map', label: 'Mapa' },
        { icon: 'ticket', label: 'Viajes' },
        { icon: 'user', label: 'Perfil' },
      ],
    ],
    [
      'driver',
      [
        { icon: 'house', label: 'Turno' },
        { icon: 'navigation', label: 'Ruta' },
        { icon: 'history', label: 'Bitácora' },
        { icon: 'user', label: 'Perfil' },
      ],
    ],
    [
      'admin',
      [
        { icon: 'layout-dashboard', label: 'Panel' },
        { icon: 'bus', label: 'Flota' },
        { icon: 'users', label: 'Usuarios' },
        { icon: 'settings', label: 'Gestión' },
      ],
    ],
  ] as const)('da las 4 pestañas de %s en el orden del Figma', (role, expected) => {
    expect(getBottomNavTabs(role)).toEqual(expected);
  });
});
