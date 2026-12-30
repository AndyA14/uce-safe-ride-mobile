// Pantalla StudentRouteFilters: conecta Filtrar rutas del módulo transit con su fuente de datos y la navegación.
// Se abre desde la burbuja de filtros de "Todas activas" y le devuelve los filtros como parámetro de StudentRoutes.
import {
  StackActions,
  useNavigation,
  useRoute,
  type NavigationProp,
  type ParamListBase,
  type RouteProp,
} from '@react-navigation/native';

import { RouteFiltersScreen, SAMPLE_STUDENT_FACULTY, SampleRouteListSource } from '@modules/transit';

import { STUDENT_ROUTES_ROUTE } from './roleTabs';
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
      initialFilters={params?.filters}
      onBack={() => navigation.goBack()}
      // popTo: vuelve a la misma pantalla de Rutas, que conserva su vista y su búsqueda.
      onApply={(filters) => navigation.dispatch(StackActions.popTo(STUDENT_ROUTES_ROUTE, { filters }))}
    />
  );
}
