// Rutas sugeridas al estudiante: las que más usa y una recomendada.
// En el backend salen de varios sitios; lo que falta está anotado en SampleForYouRoutesSource.
import type { RouteLine, RouteSummary } from './routeSummary';

/** Período del conteo de viajes: el mes en curso o desde siempre. */
export type UsagePeriod = 'month' | 'all-time';

export type RouteUsageSummary = {
  id: string;
  line: RouteLine;
  /** Código que se muestra, por ejemplo "N1". */
  lineCode: string;
  name: string;
  isFavorite: boolean;
  usage: { trips: number; period: UsagePeriod };
  /** Minutos para el próximo bus de la ruta. */
  nextBusMinutes: number;
};

/**
 * Como RouteSummary, pero con el motivo en lugar del estado, con los asientos libres en lugar de los ocupados y sin lo
 * que solo sirve para filtrar.
 */
export type RouteRecommendation = Omit<
  RouteSummary,
  'status' | 'seatsTaken' | 'direction' | 'isAccessible' | 'faculties'
> & {
  /** Por qué se recomienda. Va en la insignia, así que debe ser corto: "8 Min menos". */
  reasonText: string;
  seatsFree: number;
};

export type ForYouRoutes = {
  /** De la más usada a la menos usada. */
  mostUsed: RouteUsageSummary[];
  /** Puede no haber ninguna. */
  recommended?: RouteRecommendation;
};
