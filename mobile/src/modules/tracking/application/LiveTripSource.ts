// De dónde salen los datos del viaje en vivo. Hoy la implementa SampleLiveTripSource (datos de ejemplo);
// después, un adaptador con GET /tracking/trips/{id}/eta y followTrip de @shared/api.
import type { LiveTrip } from '../domain/liveTrip';

export interface LiveTripSource {
  /** Llama a `callback` con el estado actual y con cada cambio. Devuelve la función para dejar de escuchar. */
  watch(callback: (trip: LiveTrip) => void): () => void;
}
