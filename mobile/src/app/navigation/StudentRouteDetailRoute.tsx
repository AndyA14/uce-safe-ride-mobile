// Pantalla StudentRouteDetail: conecta Detalle de ruta del módulo tracking con su fuente de datos y la navegación.
// Se abre desde las tarjetas de Rutas (módulo transit), que solo pasan el id de la ruta.
import { useNavigation, useRoute, type NavigationProp, type ParamListBase, type RouteProp } from '@react-navigation/native';

import { RouteDetailScreen, SampleRouteDetailSource } from '@modules/tracking';

import { STUDENT_DRIVER_PROFILE_ROUTE, STUDENT_ROUTE_STOPS_ROUTE } from './roleTabs';
import type { DriverProfileParams } from './StudentDriverProfileRoute';
import { studentLiveTripSource } from './studentLiveTripSource';
import type { RouteStopsParams } from './StudentRouteStopsRoute';

/** Parámetros de StudentRouteDetail. */
export type RouteDetailParams = { routeId: string };

// Datos de ejemplo: aquí se cambian por la fuente real del backend. El viaje es el mismo de Inicio y Mapa.
const routeDetailSource = new SampleRouteDetailSource(studentLiveTripSource);

export function StudentRouteDetailRoute() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const { params } = useRoute<RouteProp<Record<string, RouteDetailParams>>>();

  const openDriver = (busNumber: string) => {
    const driverParams: DriverProfileParams = { routeId: params.routeId, busNumber };
    navigation.navigate(STUDENT_DRIVER_PROFILE_ROUTE, driverParams);
  };
  const openStops = () => {
    const stopsParams: RouteStopsParams = { routeId: params.routeId };
    navigation.navigate(STUDENT_ROUTE_STOPS_ROUTE, stopsParams);
  };

  return (
    <RouteDetailScreen
      source={routeDetailSource}
      routeId={params.routeId}
      onBack={() => navigation.goBack()}
      onDriverPress={openDriver}
      onStopsPress={openStops}
    />
  );
}
