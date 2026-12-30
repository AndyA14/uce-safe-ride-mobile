// Filtros de rutas: qué rutas cumplen lo elegido en Filtrar rutas. Lógica pura.
// Son datos simples a propósito: viajan como parámetro de navegación.
import { normalizeText } from './routeSearch';
import type { RouteDirection, RouteSummary } from './routeSummary';

/** Franja de la hora de salida. */
export type DepartureSlot = 'morning' | 'afternoon' | 'evening';

export type RouteFilters = {
  /** Texto libre; vacío no filtra. */
  origin: string;
  destination: string;
  direction: RouteDirection;
  /** null: cualquier horario. */
  slot: DepartureSlot | null;
  onlyFreeSeats: boolean;
  onlyAccessible: boolean;
  onlyMyFaculty: boolean;
};

/** Los valores que muestra el Figma. El origen debería salir de la ubicación del estudiante. */
export const INITIAL_ROUTE_FILTERS: RouteFilters = {
  origin: 'Carcelén, Quito',
  destination: 'Facultad de Ingeniería',
  direction: 'to-campus',
  slot: 'morning',
  onlyFreeSeats: true,
  onlyAccessible: true,
  onlyMyFaculty: true,
};

// Regla propia: ni el Figma ni el backend definen las franjas.
const AFTERNOON_START_HOUR = 12;
const EVENING_START_HOUR = 19;

/** Mañana antes de las 12:00, tarde de 12:00 a 18:59 y noche desde las 19:00. `departureTime` es "HH:MM". */
export function getDepartureSlot(departureTime: string): DepartureSlot {
  const hour = Number(departureTime.split(':')[0]);
  if (hour < AFTERNOON_START_HOUR) return 'morning';
  return hour < EVENING_START_HOUR ? 'afternoon' : 'evening';
}

/**
 * Regla propia: algún lugar contiene todas las palabras escritas. Lo que va después de una coma no cuenta, porque es la
 * ciudad ("Carcelén, Quito") y las paradas no la traen.
 */
function matchesPlace(text: string, places: string[]): boolean {
  const words = normalizeText(text.split(',')[0]).split(/\s+/).filter(Boolean);
  return places.map(normalizeText).some((place) => words.every((word) => place.includes(word)));
}

/** Las rutas que cumplen todos los filtros, en el mismo orden. `studentFaculty`: la facultad de su perfil. */
export function applyRouteFilters(
  routes: RouteSummary[],
  filters: RouteFilters,
  studentFaculty: string,
): RouteSummary[] {
  const faculty = normalizeText(studentFaculty);
  return routes.filter((route) => {
    // La parada de la UCE también se encuentra por las facultades a las que sirve.
    const isToCampus = route.direction === 'to-campus';
    const origins = isToCampus ? [route.origin] : [route.origin, ...route.faculties];
    const destinations = isToCampus ? [route.destination, ...route.faculties] : [route.destination];
    return (
      matchesPlace(filters.origin, origins) &&
      matchesPlace(filters.destination, destinations) &&
      route.direction === filters.direction &&
      (filters.slot === null || getDepartureSlot(route.departureTime) === filters.slot) &&
      (!filters.onlyFreeSeats || route.seatsTaken < route.seatsTotal) &&
      (!filters.onlyAccessible || route.isAccessible) &&
      (!filters.onlyMyFaculty || route.faculties.some((name) => normalizeText(name) === faculty))
    );
  });
}
