// Búsqueda de rutas por texto. Lógica pura.
import type { RouteSummary } from './routeSummary';

type SearchableRoute = Pick<RouteSummary, 'name' | 'lineCode' | 'origin' | 'destination'>;

/** Sin acentos ni mayúsculas. */
export function normalizeText(text: string): string {
  return text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
}

/**
 * Las rutas que contienen todas las palabras buscadas, en el mismo orden. Busca en el nombre, el código y las paradas
 * de origen y destino. Va por palabras para que "uce ciudadela" encuentre "UCE · Ciudadela".
 */
export function filterRoutes<T extends SearchableRoute>(routes: T[], query: string): T[] {
  const words = normalizeText(query).split(/\s+/).filter(Boolean);
  if (words.length === 0) return routes;
  return routes.filter((route) => {
    const fields = [route.name, route.lineCode, route.origin, route.destination].map(normalizeText);
    return words.every((word) => fields.some((field) => field.includes(word)));
  });
}
