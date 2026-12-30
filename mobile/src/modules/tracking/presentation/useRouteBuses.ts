// Hook de los buses de una ruta: escucha la fuente mientras la pantalla está montada.
import { useEffect, useState } from 'react';

import type { RouteBusesSource } from '../application/RouteBusesSource';
import type { RouteBuses } from '../domain/routeBuses';

/** undefined hasta que llega el primer dato; null si no hay buses de esa ruta. */
export function useRouteBuses(source: RouteBusesSource, routeId: string): RouteBuses | null | undefined {
  const [routeBuses, setRouteBuses] = useState<RouteBuses | null>();
  useEffect(() => source.watch(routeId, setRouteBuses), [source, routeId]);
  return routeBuses;
}
