// Pantalla StudentRoutes: conecta la pantalla de Rutas del módulo transit con sus fuentes de datos y la BottomNav.
// Va en app/ por lo mismo que StudentMapTab. No es una pestaña: se abre encima de ellas desde el buscador del mapa
// ("Para ti") o al aplicar filtros ("Todas activas").
import { useNavigation, useRoute, type NavigationProp, type ParamListBase, type RouteProp } from '@react-navigation/native';

import {
  SAMPLE_STUDENT_FACULTY,
  SampleForYouRoutesSource,
  SampleRouteListSource,
  StudentRoutesScreen,
  type RouteFilters,
} from '@modules/transit';

import { RoleBottomNav } from './RoleBottomNav';
import { STUDENT_ROUTE_DETAIL_ROUTE, STUDENT_ROUTE_FILTERS_ROUTE, STUDENT_ROUTE_STOPS_ROUTE } from './roleTabs';
import type { RouteDetailParams } from './StudentRouteDetailRoute';
import type { RouteStopsParams } from './StudentRouteStopsRoute';

/** Parámetros de StudentRoutes y StudentRouteFilters: los filtros aplicados, si hay. */
export type RouteFiltersParams = Record<string, { filters?: RouteFilters } | undefined>;

// Datos de ejemplo: aquí se cambian por las fuentes reales del backend.
const forYouSource = new SampleForYouRoutesSource();
const routeListSource = new SampleRouteListSource();

export function StudentRoutesRoute() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const { params } = useRoute<RouteProp<RouteFiltersParams>>();
  const filters = params?.filters;
  const openDetail = (routeId: string) => {
    const detailParams: RouteDetailParams = { routeId };
    navigation.navigate(STUDENT_ROUTE_DETAIL_ROUTE, detailParams);
  };
  const openStops = (routeId: string) => {
    const stopsParams: RouteStopsParams = { routeId };
    navigation.navigate(STUDENT_ROUTE_STOPS_ROUTE, stopsParams);
  };

  return (
    <StudentRoutesScreen
      forYouSource={forYouSource}
      routeListSource={routeListSource}
      studentFaculty={SAMPLE_STUDENT_FACULTY}
      filters={filters}
      onFilterPress={() => navigation.navigate(STUDENT_ROUTE_FILTERS_ROUTE, { filters })}
      onRoutePress={openDetail}
      onRouteStopsPress={openStops}
      bottomNav={<RoleBottomNav />}
    />
  );
}
