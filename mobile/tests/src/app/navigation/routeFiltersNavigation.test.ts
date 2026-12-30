import { CommonActions, StackRouter, type ParamListBase, type StackNavigationState } from '@react-navigation/native';

import { getApplyFiltersAction } from '@app/navigation/routeFiltersNavigation';
import {
  getTabRoute,
  ROLE_TABS_SCREEN,
  STUDENT_ROUTE_FILTERS_ROUTE,
  STUDENT_ROUTES_ROUTE,
} from '@app/navigation/roleTabs';
import { SAMPLE_ROUTE_FILTERS } from '@modules/transit/infrastructure/sampleRouteFilters';

type State = StackNavigationState<ParamListBase>;
type Action = Parameters<typeof router.getStateForAction>[1];

// El mismo router que usa RootNavigator, sin dibujar nada.
const TABS = ROLE_TABS_SCREEN.student;
const router = StackRouter({});
const options = {
  routeNames: [TABS, STUDENT_ROUTES_ROUTE, STUDENT_ROUTE_FILTERS_ROUTE],
  routeParamList: {},
  routeGetIdList: {},
};
const run = (state: State, action: Action) =>
  router.getRehydratedState(router.getStateForAction(state, action, options) ?? state, options);
const getNames = (state: State) => state.routes.map(({ name }) => name);

const map = router.getRehydratedState(
  { routes: [{ name: TABS, params: { screen: getTabRoute('student', 2) } }] },
  options,
);
const openFilters = CommonActions.navigate(STUDENT_ROUTE_FILTERS_ROUTE);
const applyFilters = getApplyFiltersAction(SAMPLE_ROUTE_FILTERS);

describe('Filtrar rutas abierta desde el mapa', () => {
  const filtersOpen = run(map, openFilters);

  it('atrás vuelve al mapa sin cambios', () => {
    expect(getNames(filtersOpen)).toEqual([TABS, STUDENT_ROUTE_FILTERS_ROUTE]);
    expect(run(filtersOpen, CommonActions.goBack()).routes).toEqual(map.routes);
  });

  it('al aplicar, Rutas ocupa su lugar con los filtros, y atrás vuelve al mapa', () => {
    const applied = run(filtersOpen, applyFilters);
    expect(getNames(applied)).toEqual([TABS, STUDENT_ROUTES_ROUTE]);
    expect(applied.routes[1].params).toEqual({ filters: SAMPLE_ROUTE_FILTERS });
    expect(run(applied, CommonActions.goBack()).routes).toEqual(map.routes);
  });
});

describe('Filtrar rutas abierta desde "Todas activas"', () => {
  it('al aplicar vuelve a la misma pantalla de Rutas, con los filtros', () => {
    const routes = run(map, CommonActions.navigate(STUDENT_ROUTES_ROUTE));
    const applied = run(run(routes, openFilters), applyFilters);
    expect(getNames(applied)).toEqual([TABS, STUDENT_ROUTES_ROUTE]);
    // La misma key: no se vuelve a montar, y conserva su vista y su búsqueda.
    expect(applied.routes[1].key).toBe(routes.routes[1].key);
    expect(applied.routes[1].params).toEqual({ filters: SAMPLE_ROUTE_FILTERS });
  });
});
