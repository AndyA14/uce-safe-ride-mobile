// Hook del detalle de una ruta: escucha la fuente mientras la pantalla está montada.
import { useEffect, useState } from 'react';

import type { RouteDetailSource } from '../application/RouteDetailSource';
import type { RouteDetail } from '../domain/routeDetail';

/** undefined hasta que llega el primer dato; null si no hay detalle de esa ruta. */
export function useRouteDetail(source: RouteDetailSource, routeId: string): RouteDetail | null | undefined {
  const [detail, setDetail] = useState<RouteDetail | null>();
  useEffect(() => source.watch(routeId, setDetail), [source, routeId]);
  return detail;
}
