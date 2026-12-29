// Las rutas en servicio.
import { useCallback } from 'react';

import type { RouteListSource } from '../application/RouteListSource';
import { useLoadable } from './useLoadable';

export function useRouteList(source: RouteListSource) {
  return useLoadable(useCallback(() => source.listInService(), [source]));
}
