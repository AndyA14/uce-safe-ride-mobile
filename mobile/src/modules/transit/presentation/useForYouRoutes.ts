// Las rutas de "Para ti": las más usadas y la recomendada.
import { useCallback } from 'react';

import type { ForYouRoutesSource } from '../application/ForYouRoutesSource';
import { useLoadable } from './useLoadable';

export function useForYouRoutes(source: ForYouRoutesSource) {
  return useLoadable(useCallback(() => source.getForYou(), [source]));
}
