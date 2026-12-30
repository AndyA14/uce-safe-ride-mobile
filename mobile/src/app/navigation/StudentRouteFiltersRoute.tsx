// Pantalla StudentRouteFilters: conecta Filtrar rutas del módulo transit con su fuente de datos y la navegación.
// Se abre desde la burbuja de filtros de "Todas activas" o del mapa, y pasa los filtros como parámetro de StudentRoutes.
import { useNavigation, useRoute, type NavigationProp, type ParamListBase, type RouteProp } from '@react-navigation/native';

import {
  RouteFiltersScreen,
  SAMPLE_ROUTE_FILTERS,
  SAMPLE_STUDENT_FACULTY,
  SampleRouteListSource,
} from '@modules/transit';

import { getApplyFiltersAction } from './routeFiltersNavigation';
import type { RouteFiltersParams } from './StudentRoutesRoute';

// Datos de ejemplo: aquí se cambian por las fuentes reales del backend.
const routeListSource = new SampleRouteListSource();

export function StudentRouteFiltersRoute() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const { params } = useRoute<RouteProp<RouteFiltersParams>>();

  return (
    <RouteFiltersScreen
      routeListSource={routeListSource}
      studentFaculty={SAMPLE_STUDENT_FACULTY}
      initialFilters={params?.filters ?? SAMPLE_ROUTE_FILTERS}
      onBack={() => navigation.goBack()}
      onApply={(filters) => navigation.dispatch(getApplyFiltersAction(filters))}
    />
  );
}
