// Textos de "Para ti". Lógica pura, sin React Native ni el tema, para poder probarla.
// "Próximo en 6 min" no está aquí: lo arma RouteCardCompact con los minutos.
import type { RouteRecommendation, RouteUsageSummary } from '../domain/forYouRoutes';

/** "Usada 14 veces este mes" si el conteo es del mes; "Usada 5 veces" si es el total. */
export function formatUsage({ trips, period }: RouteUsageSummary['usage']): string {
  const times = `Usada ${trips} ${trips === 1 ? 'vez' : 'veces'}`;
  return period === 'month' ? `${times} este mes` : times;
}

/** "12/30 libres" */
export function formatFreeSeats({ seatsFree, seatsTotal }: Pick<RouteRecommendation, 'seatsFree' | 'seatsTotal'>): string {
  return `${seatsFree}/${seatsTotal} libres`;
}

// Desviación: el Figma no define "Para ti" sin datos. Textos propios.
export const NO_FOR_YOU_TEXTS = {
  title: 'Aún no tenemos sugerencias',
  message: 'Cuando viajes, aquí verás tus rutas más usadas.',
};
