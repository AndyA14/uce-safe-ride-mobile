// Vistas de la pantalla de Rutas. Lógica pura, sin React Native ni el tema, para poder probarla.
import type { RouteFilters } from '../domain/routeFilters';

export type RoutesView = 'for-you' | 'all';

/**
 * Vista con la que se abre Rutas: "Para ti", como en el Figma desde el buscador del mapa. Si ya llega con filtros
 * (Filtrar rutas abierta desde el mapa), "Todas activas", que es la que los aplica.
 */
export function getInitialRoutesView(filters: RouteFilters | undefined): RoutesView {
  return filters ? 'all' : 'for-you';
}
