// Cómo vuelve Filtrar rutas con los filtros aplicados. Va aparte de la pantalla para poder probarlo.
import { StackActions } from '@react-navigation/native';

import type { RouteFilters } from '@modules/transit';

import { STUDENT_ROUTES_ROUTE } from './roleTabs';

/**
 * Lleva a Rutas con los filtros como parámetro. popTo sirve para los dos orígenes:
 * - Desde "Todas activas": vuelve a la misma pantalla de Rutas, que conserva su vista y su búsqueda.
 * - Desde el mapa: Rutas no está abierta, así que ocupa el lugar de Filtrar rutas y atrás vuelve al mapa.
 */
export function getApplyFiltersAction(filters: RouteFilters) {
  return StackActions.popTo(STUDENT_ROUTES_ROUTE, { filters });
}
