// De dónde salen las paradas de una ruta. Hoy la implementa SampleRouteStopsSource (datos de ejemplo);
// después, un adaptador con GET /routes/{id} y el viaje en vivo (LiveTripSource).
import type { RouteStops } from '../domain/routeStops';

export interface RouteStopsSource {
  /**
   * Llama a `callback` con el estado actual y con cada cambio; con null si no hay datos de esa ruta.
   * Devuelve la función para dejar de escuchar.
   */
  watch(routeId: string, callback: (routeStops: RouteStops | null) => void): () => void;
}
