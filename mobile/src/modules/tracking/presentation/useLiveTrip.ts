// Hooks del viaje en vivo: escucha la fuente mientras la pantalla está montada, y un reloj para "hace N s".
import { useEffect, useState } from 'react';

import type { LiveTripSource } from '../application/LiveTripSource';
import type { LiveTrip } from '../domain/liveTrip';

/** El último estado del viaje; undefined hasta que llega el primero. */
export function useLiveTrip(source: LiveTripSource): LiveTrip | undefined {
  const [trip, setTrip] = useState<LiveTrip>();
  useEffect(() => source.watch(setTrip), [source]);
  return trip;
}

/** La hora actual en ms, que se actualiza cada segundo aunque no lleguen datos. */
export function useNow(): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);
  return now;
}
