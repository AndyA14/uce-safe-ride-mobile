// De dónde salen las rutas en servicio. Hoy la implementa SampleRouteListSource (datos de ejemplo);
// después, un adaptador con GET /routes y GET /trips/upcoming.
import type { RouteSummary } from '../domain/routeSummary';

export interface RouteListSource {
  /** Las rutas en servicio, cada una con su próximo viaje. */
  listInService(): Promise<RouteSummary[]>;
}
