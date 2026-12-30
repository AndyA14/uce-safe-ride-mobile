// De dónde salen los buses de una ruta. Hoy la implementa SampleRouteBusesSource (datos de ejemplo);
// después, un adaptador con GET /trips/upcoming y el viaje en vivo.
import type { RouteBuses } from '../domain/routeBuses';

export interface RouteBusesSource {
  /**
   * Llama a `callback` con el estado actual y con cada cambio; con null si no hay buses de esa ruta. Devuelve la función
   * para dejar de escuchar.
   */
  watch(routeId: string, callback: (routeBuses: RouteBuses | null) => void): () => void;
}
