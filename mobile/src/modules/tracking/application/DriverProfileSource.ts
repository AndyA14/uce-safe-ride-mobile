// De dónde sale el perfil del conductor. Hoy la implementa SampleDriverProfileSource (datos de ejemplo);
// después, un adaptador con GET /ratings/drivers/{driver_id} y el detalle de la ruta (RouteDetailSource).
import type { DriverProfile } from '../domain/driverProfile';

export interface DriverProfileSource {
  /**
   * El conductor que hoy lleva ese bus de la ruta. Llama a `callback` con el estado actual y con cada cambio; con null
   * si no hay perfil. Devuelve la función para dejar de escuchar.
   */
  watch(routeId: string, busNumber: string, callback: (profile: DriverProfile | null) => void): () => void;
}
