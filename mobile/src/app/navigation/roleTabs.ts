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

/** Ruta de la pestaña `tab` del rol. */
export function getTabRoute(role: SessionRole, tab: TabNumber): string {
  return ROLE_TAB_ROUTES[role][tab - 1];
}

/** Número de pestaña de una ruta del rol. Si la ruta no es una pestaña del rol, la 1. */
export function getTabNumber(role: SessionRole, routeName: string): TabNumber {
  const index = ROLE_TAB_ROUTES[role].indexOf(routeName);
  return (index === -1 ? 1 : index + 1) as TabNumber;
}
