// Pestañas del BottomNav por rol, según el Figma (variantes Rol × Activo).
// Lógica pura: no importa el tema ni componentes, para poder probarla (IconName solo es un tipo).
import type { IconName } from '@shared/ui/atoms';

export type BottomNavRole = 'student' | 'driver' | 'admin';

/** Posición de la pestaña, igual que la propiedad "Activo" del Figma (1 a 4). */
export type BottomNavTabNumber = 1 | 2 | 3 | 4;

export type BottomNavTab = { icon: IconName; label: string };

// Siempre 4 pestañas, en el orden del Figma.
type RoleTabs = readonly [BottomNavTab, BottomNavTab, BottomNavTab, BottomNavTab];

const TABS: Record<BottomNavRole, RoleTabs> = {
  student: [
    { icon: 'house', label: 'Inicio' },
    { icon: 'map', label: 'Mapa' },
    { icon: 'ticket', label: 'Viajes' },
    { icon: 'user', label: 'Perfil' },
  ],
  driver: [
    { icon: 'house', label: 'Turno' },
    { icon: 'navigation', label: 'Ruta' },
    { icon: 'history', label: 'Bitácora' },
    { icon: 'user', label: 'Perfil' },
  ],
  admin: [
    { icon: 'layout-dashboard', label: 'Panel' },
    { icon: 'bus', label: 'Flota' },
    { icon: 'users', label: 'Usuarios' },
    { icon: 'settings', label: 'Gestión' },
  ],
};

/** Las 4 pestañas de un rol, en orden (la primera es la pestaña 1). */
export function getBottomNavTabs(role: BottomNavRole): RoleTabs {
  return TABS[role];
}
