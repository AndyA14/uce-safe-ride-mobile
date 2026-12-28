// Navegador de pestañas de un rol: 4 pestañas, en el orden de la BottomNav del Figma.
// La barra propia del navegador se oculta: la BottomNav la pone cada plantilla (prop bottomNav)
// con RoleBottomNav, para no duplicarla.
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import type { ComponentType } from 'react';

import { ROLE_TAB_ROUTES, type SessionRole } from './roleTabs';
import { StudentHomeTab } from './StudentHomeTab';
import { StudentMapTab } from './StudentMapTab';
import { TemporaryTabScreen } from './TemporaryTabScreen';

const Tab = createBottomTabNavigator();

// Pantallas reales de las pestañas, por nombre de ruta (roleTabs.ts).
const TAB_SCREENS: Record<string, ComponentType | undefined> = {
  StudentHome: StudentHomeTab,
  StudentMap: StudentMapTab,
};

// Sin barra del navegador: la dibuja la plantilla de cada pantalla.
const hideTabBar = () => null;

export function RoleTabsNavigator({ role }: { role: SessionRole }) {
  return (
    <Tab.Navigator screenOptions={{ headerShown: false }} tabBar={hideTabBar}>
      {ROLE_TAB_ROUTES[role].map((name) => (
        // TEMPORAL (USR-87): las pestañas que aún no tienen pantalla usan la de prueba.
        <Tab.Screen key={name} name={name} component={TAB_SCREENS[name] ?? TemporaryTabScreen} />
      ))}
    </Tab.Navigator>
  );
}
