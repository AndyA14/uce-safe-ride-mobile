// Pestaña StudentHome: conecta la pantalla del módulo riders con sus fuentes de datos, la pestaña Mapa y la BottomNav.
// Va en app/ por lo mismo que StudentMapTab.
import { useNavigation, type NavigationProp, type ParamListBase } from '@react-navigation/native';

import { SampleStudentHomeSource, StudentHomeScreen } from '@modules/riders';
import { SampleNearbyStopSource } from '@modules/transit';

import { RoleBottomNav } from './RoleBottomNav';
import { getTabRoute } from './roleTabs';
import { studentLiveTripSource } from './studentLiveTripSource';

// Datos de ejemplo: aquí se cambian por las fuentes reales del backend.
const homeSource = new SampleStudentHomeSource();
const nearbyStopSource = new SampleNearbyStopSource();
const MAP_ROUTE = getTabRoute('student', 2);

export function StudentHomeTab() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  return (
    <StudentHomeScreen
      homeSource={homeSource}
      liveTripSource={studentLiveTripSource}
      nearbyStopSource={nearbyStopSource}
      onOpenMap={() => navigation.navigate(MAP_ROUTE)}
      bottomNav={<RoleBottomNav />}
    />
  );
}
