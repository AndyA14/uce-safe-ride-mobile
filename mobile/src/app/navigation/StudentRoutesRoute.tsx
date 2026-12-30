// Pantalla StudentRoutes: conecta la pantalla de Rutas del módulo transit con sus fuentes de datos y la BottomNav.
// Va en app/ por lo mismo que StudentMapTab. No es una pestaña: se abre encima de ellas desde el buscador del mapa.
import { useNavigation, useRoute, type NavigationProp, type ParamListBase, type RouteProp } from '@react-navigation/native';

import {
  SAMPLE_STUDENT_FACULTY,
  SampleForYouRoutesSource,
  SampleRouteListSource,
  StudentRoutesScreen,
  type RouteFilters,
} from '@modules/transit';

import { RoleBottomNav } from './RoleBottomNav';
import { STUDENT_ROUTE_FILTERS_ROUTE } from './roleTabs';

/** Parámetros de StudentRoutes y StudentRouteFilters: los filtros aplicados, si hay. */
export type RouteFiltersParams = Record<string, { filters?: RouteFilters } | undefined>;

// Datos de ejemplo: aquí se cambian por las fuentes reales del backend.
const forYouSource = new SampleForYouRoutesSource();
const routeListSource = new SampleRouteListSource();

export function StudentRoutesRoute() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const { params } = useRoute<RouteProp<RouteFiltersParams>>();
  const filters = params?.filters;

  return (
    <StudentRoutesScreen
      forYouSource={forYouSource}
      routeListSource={routeListSource}
      studentFaculty={SAMPLE_STUDENT_FACULTY}
      filters={filters}
      onFilterPress={() => navigation.navigate(STUDENT_ROUTE_FILTERS_ROUTE, { filters })}
      bottomNav={<RoleBottomNav />}
    />
  );
}
