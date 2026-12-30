// Pantalla StudentRouteBuses: conecta Buses de la ruta del módulo tracking con su fuente de datos y la navegación.
// Se abre desde el mapa de Paradas de la ruta.
import { useNavigation, useRoute, type NavigationProp, type ParamListBase, type RouteProp } from '@react-navigation/native';

import { RouteBusesScreen, SampleRouteBusesSource, SampleRouteDetailSource } from '@modules/tracking';

import { STUDENT_DRIVER_PROFILE_ROUTE, STUDENT_ROUTE_DETAIL_ROUTE } from './roleTabs';
import type { DriverProfileParams } from './StudentDriverProfileRoute';
import { studentLiveTripSource } from './studentLiveTripSource';
import type { RouteDetailParams } from './StudentRouteDetailRoute';

/** Parámetros de StudentRouteBuses. */
export type RouteBusesParams = { routeId: string };

// Datos de ejemplo: aquí se cambian por la fuente real del backend. El viaje es el mismo de Inicio y Mapa.
const routeBusesSource = new SampleRouteBusesSource(new SampleRouteDetailSource(studentLiveTripSource));

export function StudentRouteBusesRoute() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const { params } = useRoute<RouteProp<Record<string, RouteBusesParams>>>();
  const { routeId } = params;

  const openDriver = (busNumber: string) => {
    const driverParams: DriverProfileParams = { routeId, busNumber };
    navigation.navigate(STUDENT_DRIVER_PROFILE_ROUTE, driverParams);
  };
  const openRouteDetail = () => {
    const detailParams: RouteDetailParams = { routeId };
    navigation.navigate(STUDENT_ROUTE_DETAIL_ROUTE, detailParams);
  };

  return (
    <RouteBusesScreen
      source={routeBusesSource}
      routeId={routeId}
      onBack={() => navigation.goBack()}
      onDriverPress={openDriver}
      onRouteDetailPress={openRouteDetail}
    />
  );
}
