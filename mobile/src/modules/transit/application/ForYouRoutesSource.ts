// De dónde salen las rutas de "Para ti". Hoy la implementa SampleForYouRoutesSource (datos de ejemplo);
// después, un adaptador con GET /riders/me/usage, GET /riders/me/for-you y GET /routes.
import type { ForYouRoutes } from '../domain/forYouRoutes';

export interface ForYouRoutesSource {
  /** Las rutas más usadas por el estudiante y la recomendada. */
  getForYou(): Promise<ForYouRoutes>;
}
