import {
  ROLE_TABS_SCREEN,
  ROLE_TAB_ROUTES,
  getTabNumber,
  getTabRoute,
  type SessionRole,
} from '@app/navigation/roleTabs';
import { getBottomNavTabs } from '@shared/ui/organisms/bottomNavTabs';

const ROLES: SessionRole[] = ['student', 'driver', 'admin'];

describe('ROLE_TAB_ROUTES', () => {
  it('cada rol tiene una ruta por cada pestaña de la BottomNav', () => {
    for (const role of ROLES) {
      expect(ROLE_TAB_ROUTES[role]).toHaveLength(getBottomNavTabs(role).length);
    }
  });

  it('no hay nombres de ruta repetidos entre roles ni con las pantallas de pestañas', () => {
    const names = [...ROLES.flatMap((role) => ROLE_TAB_ROUTES[role]), ...Object.values(ROLE_TABS_SCREEN)];
    expect(new Set(names).size).toBe(names.length);
  });

  it('la primera pestaña es Inicio, Turno y Panel', () => {
    expect(getBottomNavTabs('student')[0].label).toBe('Inicio');
    expect(getBottomNavTabs('driver')[0].label).toBe('Turno');
    expect(getBottomNavTabs('admin')[0].label).toBe('Panel');
    expect(getTabRoute('student', 1)).toBe('StudentHome');
    expect(getTabRoute('driver', 1)).toBe('DriverShift');
    expect(getTabRoute('admin', 1)).toBe('AdminPanel');
  });
});

describe('getTabRoute y getTabNumber', () => {
  it('son inversas para las 4 pestañas de cada rol', () => {
    for (const role of ROLES) {
      for (const tab of [1, 2, 3, 4] as const) {
        expect(getTabNumber(role, getTabRoute(role, tab))).toBe(tab);
      }
    }
  });

  it('una ruta que no es del rol cae en la pestaña 1', () => {
    expect(getTabNumber('student', 'DriverRoute')).toBe(1);
    expect(getTabNumber('admin', 'NoExiste')).toBe(1);
  });
});
