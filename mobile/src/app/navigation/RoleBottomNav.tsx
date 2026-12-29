// BottomNav conectada a la navegación: marca la pestaña de la ruta actual y navega al tocar otra.
// En una pantalla abierta encima de las pestañas marca la que indica roleTabs.ts y, al tocar una, vuelve a ellas.
// Cada pantalla de pestaña la pasa a su plantilla (prop bottomNav); la plantilla la coloca
// como en el Figma (margen 24, 34 abajo) y la BottomNav trae sus 68 de alto.
import { StackActions, useNavigation, useRoute, type NavigationProp, type ParamListBase } from '@react-navigation/native';

import { BottomNav } from '@shared/ui/organisms';

import { useSessionRole } from '../session/useSessionRole';
import { getTabNumber, getTabRoute, isTabRoute, ROLE_TABS_SCREEN, type TabNumber } from './roleTabs';

export function RoleBottomNav() {
  const { role } = useSessionRole();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const route = useRoute();

  const openTab = (tab: TabNumber) => {
    const tabRoute = getTabRoute(role, tab);
    if (isTabRoute(role, route.name)) {
      navigation.navigate(tabRoute);
    } else {
      // popTo y no navigate: cierra esta pantalla y vuelve a las pestañas ya montadas, sin abrir otras encima.
      navigation.dispatch(StackActions.popTo(ROLE_TABS_SCREEN[role], { screen: tabRoute }));
    }
  };

  return (
    <BottomNav
      role={role}
      activeTab={getTabNumber(role, route.name)}
      onTabPress={openTab}
    />
  );
}
