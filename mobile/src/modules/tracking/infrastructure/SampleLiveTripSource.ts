// Fuente de ejemplo del viaje en vivo: mueve el bus por la ruta cada segundo, sin red.
// La reemplaza el adaptador del backend cuando exista (ver LiveTripSource).
import type { LiveTripSource } from '../application/LiveTripSource';
import type { LiveTrip } from '../domain/liveTrip';
import {
  buildSampleLiveTrip,
  SAMPLE_METERS_PER_SECOND,
  SAMPLE_MY_STOP_METERS,
  SAMPLE_START_METERS,
} from './sampleLiveTrip';

const TICK_MS = 1000;
// Pasos hasta la parada, más uno: por el redondeo de los metros puede faltar una fracción en el último.
const LAST_STEP = Math.ceil((SAMPLE_MY_STOP_METERS - SAMPLE_START_METERS) / SAMPLE_METERS_PER_SECOND) + 1;

export class SampleLiveTripSource implements LiveTripSource {
  // El recorrido empieza con el primer watch y es el mismo para todos: Inicio y Mapa muestran el mismo bus.
  private startedAt?: number;

  watch(callback: (trip: LiveTrip) => void): () => void {
    const startedAt = (this.startedAt ??= Date.now());
    const emit = () => {
      const now = Date.now();
      // Al llegar a la parada vuelve a empezar, para que el ejemplo no se quede quieto.
      const step = Math.round((now - startedAt) / TICK_MS) % (LAST_STEP + 1);
      const meters = Math.min(SAMPLE_START_METERS + step * SAMPLE_METERS_PER_SECOND, SAMPLE_MY_STOP_METERS);
      callback(buildSampleLiveTrip(meters, now));
    };

    emit();
    const timer = setInterval(emit, TICK_MS);
    return () => clearInterval(timer);
  }
}
