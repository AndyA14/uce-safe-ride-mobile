// Pantalla StudentRouteStops: conecta Paradas de la ruta del módulo tracking con su fuente de datos y la navegación.
// Se abre desde Detalle de ruta, Perfil del conductor y la primera tarjeta de "Para ti" (módulo transit).
import { useNavigation, useRoute, type RouteProp } from '@react-navigation/native';

import { RouteStopsScreen, SampleRouteStopsSource } from '@modules/tracking';

import { studentLiveTripSource } from './studentLiveTripSource';

/** Parámetros de StudentRouteStops. */
export type RouteStopsParams = { routeId: string };

// Datos de ejemplo: aquí se cambian por la fuente real del backend. El viaje es el mismo de Inicio y Mapa.
const routeStopsSource = new SampleRouteStopsSource(studentLiveTripSource);

export function StudentRouteStopsRoute() {
  const navigation = useNavigation();
  const { params } = useRoute<RouteProp<Record<string, RouteStopsParams>>>();

  return <RouteStopsScreen source={routeStopsSource} routeId={params.routeId} onBack={() => navigation.goBack()} />;
}
