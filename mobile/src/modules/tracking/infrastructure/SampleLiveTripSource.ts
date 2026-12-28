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

export class SampleLiveTripSource implements LiveTripSource {
  watch(callback: (trip: LiveTrip) => void): () => void {
    let meters = SAMPLE_START_METERS;
    const emit = () => callback(buildSampleLiveTrip(meters, Date.now()));

    emit();
    const timer = setInterval(() => {
      // Al llegar a la parada vuelve a empezar, para que el ejemplo no se quede quieto.
      meters =
        meters >= SAMPLE_MY_STOP_METERS
          ? SAMPLE_START_METERS
          : Math.min(meters + SAMPLE_METERS_PER_SECOND, SAMPLE_MY_STOP_METERS);
      emit();
    }, TICK_MS);
    return () => clearInterval(timer);
  }
}
