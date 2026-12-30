// Pestañas de cada rol en la navegación: nombre de la ruta de cada una y su número en la BottomNav.
// Lógica pura, sin React Native ni React Navigation, para poder probarla con Jest (los tipos solo son tipos).
import type { BottomNavProps } from '@shared/ui/organisms';

/** Rol de la sesión: el mismo que usa la BottomNav. */
export type SessionRole = BottomNavProps['role'];
/** Número de la pestaña (1 a 4), igual que "Activo" del Figma. */
export type TabNumber = BottomNavProps['activeTab'];

type RoleRoutes = readonly [string, string, string, string];

// Una ruta por pestaña, en el mismo orden que bottomNavTabs (Figma, variantes Rol × Activo):
// estudiante Inicio, Mapa, Viajes, Perfil; conductor Turno, Ruta, Bitácora, Perfil;
// admin Panel, Flota, Usuarios, Gestión. La primera es la pestaña inicial.
export const ROLE_TAB_ROUTES: Record<SessionRole, RoleRoutes> = {
  student: ['StudentHome', 'StudentMap', 'StudentTrips', 'StudentProfile'],
  driver: ['DriverShift', 'DriverRoute', 'DriverLog', 'DriverProfile'],
  admin: ['AdminPanel', 'AdminFleet', 'AdminUsers', 'AdminManagement'],
};

// Nombre de la pantalla del navegador raíz que contiene las pestañas de cada rol.
export const ROLE_TABS_SCREEN: Record<SessionRole, string> = {
  student: 'StudentTabs',
  driver: 'DriverTabs',
  admin: 'AdminTabs',
};

/** Pantalla del estudiante con la lista de rutas: va en el navegador raíz, encima de las pestañas. */
export const STUDENT_ROUTES_ROUTE = 'StudentRoutes';
/** Pantalla del estudiante para filtrar esa lista. No tiene BottomNav. */
export const STUDENT_ROUTE_FILTERS_ROUTE = 'StudentRouteFilters';
/** Pantalla del estudiante con el detalle de una ruta. No tiene BottomNav. */
export const STUDENT_ROUTE_DETAIL_ROUTE = 'StudentRouteDetail';
/** Pantalla del estudiante con las paradas de una ruta. No tiene BottomNav. */
export const STUDENT_ROUTE_STOPS_ROUTE = 'StudentRouteStops';
/** Pantalla del estudiante con el perfil del conductor de una ruta. No tiene BottomNav. */
export const STUDENT_DRIVER_PROFILE_ROUTE = 'StudentDriverProfile';
/** Pantalla del estudiante con los buses de una ruta. No tiene BottomNav. */
export const STUDENT_ROUTE_BUSES_ROUTE = 'StudentRouteBuses';

// Pantallas que no son pestañas pero muestran la BottomNav: la pestaña que marcan como activa (Figma, "Activo").
const STACK_ROUTE_TAB: Record<string, TabNumber | undefined> = {
  [STUDENT_ROUTES_ROUTE]: 2, // Mapa
};

/** Ruta de la pestaña `tab` del rol. */
export function getTabRoute(role: SessionRole, tab: TabNumber): string {
  return ROLE_TAB_ROUTES[role][tab - 1];
}

/** Si la ruta es una de las pestañas del rol. */
export function isTabRoute(role: SessionRole, routeName: string): boolean {
  return ROLE_TAB_ROUTES[role].includes(routeName);
}

/** Pestaña que marca una ruta: la suya, la asignada en STACK_ROUTE_TAB o, si no tiene, la 1. */
export function getTabNumber(role: SessionRole, routeName: string): TabNumber {
  const index = ROLE_TAB_ROUTES[role].indexOf(routeName);
  if (index === -1) return STACK_ROUTE_TAB[routeName] ?? 1;
  return (index + 1) as TabNumber;
}
