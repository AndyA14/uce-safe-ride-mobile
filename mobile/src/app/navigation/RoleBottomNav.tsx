// BottomNav conectada a la navegación: marca la pestaña de la ruta actual y navega al tocar otra.
// Cada pantalla de pestaña la pasa a su plantilla (prop bottomNav); la plantilla la coloca
// como en el Figma (margen 24, 34 abajo) y la BottomNav trae sus 68 de alto.
import { useNavigation, useRoute, type NavigationProp, type ParamListBase } from '@react-navigation/native';

import { BottomNav } from '@shared/ui/organisms';

import { useSessionRole } from '../session/useSessionRole';
import { getTabNumber, getTabRoute } from './roleTabs';

export function RoleBottomNav() {
  const { role } = useSessionRole();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const route = useRoute();

  return (
    <BottomNav
      role={role}
      activeTab={getTabNumber(role, route.name)}
      onTabPress={(tab) => navigation.navigate(getTabRoute(role, tab))}
    />
  );
}
