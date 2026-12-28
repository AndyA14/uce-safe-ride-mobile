// De dónde salen las paradas cercanas. Hoy la implementa SampleNearbyStopSource (datos de ejemplo);
// después, un adaptador con GET /stops/nearby, que necesita la ubicación del teléfono (lat y lng).
import type { NearbyStop } from '../domain/nearbyStop';

export interface NearbyStopSource {
  /** Las paradas cercanas, de la más próxima a la más lejana, como las ordena el backend. */
  listNearby(): Promise<NearbyStop[]>;
}
