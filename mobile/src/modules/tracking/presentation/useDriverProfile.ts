// Hook del perfil del conductor: escucha la fuente mientras la pantalla está montada.
import { useEffect, useState } from 'react';

import type { DriverProfileSource } from '../application/DriverProfileSource';
import type { DriverProfile } from '../domain/driverProfile';

/** undefined hasta que llega el primer dato; null si no hay perfil del conductor de ese bus. */
export function useDriverProfile(
  source: DriverProfileSource,
  routeId: string,
  busNumber: string,
): DriverProfile | null | undefined {
  const [profile, setProfile] = useState<DriverProfile | null>();
  useEffect(() => source.watch(routeId, busNumber, setProfile), [source, routeId, busNumber]);
  return profile;
}
