// Pantalla StudentDriverProfile: conecta Perfil del conductor del módulo tracking con su fuente de datos y la navegación.
// Se abre desde los datos del encabezado de Detalle de ruta y desde Buses de la ruta.
import {
  StackActions,
  useNavigation,
  useRoute,
  type NavigationProp,
  type ParamListBase,
  type RouteProp,
} from '@react-navigation/native';

import { DriverProfileScreen, SampleDriverProfileSource, SampleRouteDetailSource } from '@modules/tracking';

import { getTabRoute, ROLE_TABS_SCREEN, STUDENT_ROUTE_STOPS_ROUTE } from './roleTabs';
import { studentLiveTripSource } from './studentLiveTripSource';
import type { RouteStopsParams } from './StudentRouteStopsRoute';

/** Parámetros de StudentDriverProfile. */
export type DriverProfileParams = { routeId: string; busNumber: string };

// Datos de ejemplo: aquí se cambian por la fuente real del backend. El viaje es el mismo de Inicio y Mapa.
const driverProfileSource = new SampleDriverProfileSource(new SampleRouteDetailSource(studentLiveTripSource));
const MAP_ROUTE = getTabRoute('student', 2);

export function StudentDriverProfileRoute() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const { params } = useRoute<RouteProp<Record<string, DriverProfileParams>>>();

  const openStops = () => {
    const stopsParams: RouteStopsParams = { routeId: params.routeId };
    navigation.navigate(STUDENT_ROUTE_STOPS_ROUTE, stopsParams);
  };
  // popTo y no navigate: vuelve a las pestañas ya montadas, sin abrir otras encima (igual que RoleBottomNav).
  const openMap = () => navigation.dispatch(StackActions.popTo(ROLE_TABS_SCREEN.student, { screen: MAP_ROUTE }));

  return (
    <DriverProfileScreen
      source={driverProfileSource}
      routeId={params.routeId}
      busNumber={params.busNumber}
      onBack={() => navigation.goBack()}
      onStopsPress={openStops}
      onMapPress={openMap}
    />
  );
}
