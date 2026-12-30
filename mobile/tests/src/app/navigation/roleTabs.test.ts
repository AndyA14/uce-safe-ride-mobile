import {
  ROLE_TABS_SCREEN,
  ROLE_TAB_ROUTES,
  STUDENT_DRIVER_PROFILE_ROUTE,
  STUDENT_ROUTE_BUSES_ROUTE,
  STUDENT_ROUTE_DETAIL_ROUTE,
  STUDENT_ROUTE_FILTERS_ROUTE,
  STUDENT_ROUTE_STOPS_ROUTE,
  STUDENT_ROUTES_ROUTE,
  getTabNumber,
  getTabRoute,
  isTabRoute,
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
    const names = [
      ...ROLES.flatMap((role) => ROLE_TAB_ROUTES[role]),
      ...Object.values(ROLE_TABS_SCREEN),
      STUDENT_ROUTES_ROUTE,
      STUDENT_ROUTE_FILTERS_ROUTE,
      STUDENT_ROUTE_DETAIL_ROUTE,
      STUDENT_ROUTE_STOPS_ROUTE,
      STUDENT_DRIVER_PROFILE_ROUTE,
      STUDENT_ROUTE_BUSES_ROUTE,
    ];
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

  it('la lista de rutas no es una pestaña, pero marca Mapa', () => {
    expect(isTabRoute('student', STUDENT_ROUTES_ROUTE)).toBe(false);
    expect(isTabRoute('student', 'StudentMap')).toBe(true);
    const tab = getTabNumber('student', STUDENT_ROUTES_ROUTE);
    expect(getBottomNavTabs('student')[tab - 1].label).toBe('Mapa');
  });
});
