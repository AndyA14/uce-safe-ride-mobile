// Pantalla StudentRouteStops: conecta Paradas de la ruta del módulo tracking con su fuente de datos y la navegación.
// Se abre desde Detalle de ruta, Perfil del conductor y la primera tarjeta de "Para ti" (módulo transit).
import { useNavigation, useRoute, type NavigationProp, type ParamListBase, type RouteProp } from '@react-navigation/native';

import { RouteStopsScreen, SampleRouteStopsSource } from '@modules/tracking';

import { STUDENT_ROUTE_BUSES_ROUTE } from './roleTabs';
import { studentLiveTripSource } from './studentLiveTripSource';
import type { RouteBusesParams } from './StudentRouteBusesRoute';

/** Parámetros de StudentRouteStops. */
export type RouteStopsParams = { routeId: string };

// Datos de ejemplo: aquí se cambian por la fuente real del backend. El viaje es el mismo de Inicio y Mapa.
const routeStopsSource = new SampleRouteStopsSource(studentLiveTripSource);

export function StudentRouteStopsRoute() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const { params } = useRoute<RouteProp<Record<string, RouteStopsParams>>>();

  const openBuses = () => {
    const busesParams: RouteBusesParams = { routeId: params.routeId };
    navigation.navigate(STUDENT_ROUTE_BUSES_ROUTE, busesParams);
  };

  return (
    <RouteStopsScreen
      source={routeStopsSource}
      routeId={params.routeId}
      onBack={() => navigation.goBack()}
      onBusesPress={openBuses}
    />
  );
}
