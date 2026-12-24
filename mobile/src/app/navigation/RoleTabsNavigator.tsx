// Navegador de pestañas de un rol: 4 pestañas, en el orden de la BottomNav del Figma.
// La barra propia del navegador se oculta: la BottomNav la pone cada plantilla (prop bottomNav)
// con RoleBottomNav, para no duplicarla.
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';

import { ROLE_TAB_ROUTES, type SessionRole } from './roleTabs';
import { TemporaryTabScreen } from './TemporaryTabScreen';

const Tab = createBottomTabNavigator();

// Sin barra del navegador: la dibuja la plantilla de cada pantalla.
const hideTabBar = () => null;

export function RoleTabsNavigator({ role }: { role: SessionRole }) {
  return (
    <Tab.Navigator screenOptions={{ headerShown: false }} tabBar={hideTabBar}>
      {ROLE_TAB_ROUTES[role].map((name) => (
        // TEMPORAL (USR-87): todas las pestañas usan la pantalla de prueba.
        <Tab.Screen key={name} name={name} component={TemporaryTabScreen} />
      ))}
    </Tab.Navigator>
  );
}
