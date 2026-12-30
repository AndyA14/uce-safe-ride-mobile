// Pantalla StudentRouteDetail: conecta Detalle de ruta del módulo tracking con su fuente de datos y la navegación.
// Se abre desde las tarjetas de Rutas (módulo transit), que solo pasan el id de la ruta.
import { useNavigation, useRoute, type RouteProp } from '@react-navigation/native';

import { RouteDetailScreen, SampleRouteDetailSource } from '@modules/tracking';

import { studentLiveTripSource } from './studentLiveTripSource';

/** Parámetros de StudentRouteDetail. */
export type RouteDetailParams = { routeId: string };

// Datos de ejemplo: aquí se cambian por la fuente real del backend. El viaje es el mismo de Inicio y Mapa.
const routeDetailSource = new SampleRouteDetailSource(studentLiveTripSource);

export function StudentRouteDetailRoute() {
  const navigation = useNavigation();
  const { params } = useRoute<RouteProp<Record<string, RouteDetailParams>>>();

  return <RouteDetailScreen source={routeDetailSource} routeId={params.routeId} onBack={() => navigation.goBack()} />;
}
