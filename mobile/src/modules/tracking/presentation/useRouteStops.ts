// Hook de las paradas de una ruta: escucha la fuente mientras la pantalla está montada.
import { useEffect, useState } from 'react';

import type { RouteStopsSource } from '../application/RouteStopsSource';
import type { RouteStops } from '../domain/routeStops';

/** undefined hasta que llega el primer dato; null si no hay datos de esa ruta. */
export function useRouteStops(source: RouteStopsSource, routeId: string): RouteStops | null | undefined {
  const [routeStops, setRouteStops] = useState<RouteStops | null>();
  useEffect(() => source.watch(routeId, setRouteStops), [source, routeId]);
  return routeStops;
}
