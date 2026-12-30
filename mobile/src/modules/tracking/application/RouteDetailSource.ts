// De dónde sale el detalle de una ruta. Hoy la implementa SampleRouteDetailSource (datos de ejemplo);
// después, un adaptador con GET /routes/{id}, GET /trips/upcoming y el viaje en vivo (LiveTripSource).
//
// El adaptador traduce los estados y la pantalla no cambia: TripOut.status va a `tripStatus` y TripOut.bus_status, que
// puede ser nulo, a `busStatus` (los valores están en domain/tripStatus.ts). El perfil del conductor usa los mismos.
import type { RouteDetail } from '../domain/routeDetail';

export interface RouteDetailSource {
  /**
   * Llama a `callback` con el estado actual y con cada cambio; con null si no hay detalle de esa ruta.
   * Devuelve la función para dejar de escuchar.
   */
  watch(routeId: string, callback: (detail: RouteDetail | null) => void): () => void;
}
