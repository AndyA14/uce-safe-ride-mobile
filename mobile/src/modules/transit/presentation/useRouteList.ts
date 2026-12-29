// Carga las rutas en servicio: cargando, error (con reintento) o listas. La lista vacía también es "ready".
import { useCallback, useEffect, useState } from 'react';

import type { RouteListSource } from '../application/RouteListSource';
import type { RouteSummary } from '../domain/routeSummary';

export type RouteListState =
  | { status: 'loading' }
  | { status: 'error' }
  | { status: 'ready'; routes: RouteSummary[] };

export function useRouteList(source: RouteListSource): { state: RouteListState; retry: () => void } {
  const [state, setState] = useState<RouteListState>({ status: 'loading' });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let active = true;
    source.listInService().then(
      (routes) => {
        if (active) setState({ status: 'ready', routes });
      },
      () => {
        if (active) setState({ status: 'error' });
      },
    );
    return () => {
      active = false;
    };
  }, [source, attempt]);

  const retry = useCallback(() => {
    setState({ status: 'loading' });
    setAttempt((current) => current + 1);
  }, []);

  return { state, retry };
}
