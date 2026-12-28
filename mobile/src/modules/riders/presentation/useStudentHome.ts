// Hooks de la pantalla de inicio: carga los datos una vez y sigue la hora del teléfono para el saludo.
import { useCallback, useEffect, useState } from 'react';

import type { NearbyStop, NearbyStopSource } from '@modules/transit';

import type { StudentHomeSource } from '../application/StudentHomeSource';
import type { StudentHome } from '../domain/studentHome';

const HOUR_CHECK_MS = 60_000;

// El valor que carga la función; undefined hasta que llega. `load` debe ser estable entre renders.
function useLoaded<T>(load: () => Promise<T>): T | undefined {
  const [value, setValue] = useState<T>();
  useEffect(() => {
    let active = true;
    load().then(
      (loaded) => {
        if (active) setValue(() => loaded);
      },
      // El Figma no define el error. Con datos de ejemplo no ocurre; con los reales hay que avisar.
      () => undefined,
    );
    return () => {
      active = false;
    };
  }, [load]);
  return value;
}

export function useStudentHome(source: StudentHomeSource): StudentHome | undefined {
  return useLoaded(useCallback(() => source.getHome(), [source]));
}

export function useNearbyStops(source: NearbyStopSource): NearbyStop[] | undefined {
  return useLoaded(useCallback(() => source.listNearby(), [source]));
}

/** La hora local, de 0 a 23. La pestaña queda montada, así que se revisa cada minuto. */
export function useCurrentHour(): number {
  const [hour, setHour] = useState(() => new Date().getHours());
  useEffect(() => {
    const timer = setInterval(() => setHour(new Date().getHours()), HOUR_CHECK_MS);
    return () => clearInterval(timer);
  }, []);
  return hour;
}
