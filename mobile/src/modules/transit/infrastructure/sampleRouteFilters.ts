// Valores iniciales de EJEMPLO de Filtrar rutas: los que muestra el Figma, no datos reales del estudiante. Con datos
// reales, el origen saldrá de su ubicación y el destino, de su facultad (`faculty` de GET /riders/me).
import type { RouteFilters } from '../domain/routeFilters';

export const SAMPLE_ROUTE_FILTERS: RouteFilters = {
  origin: 'Carcelén, Quito',
  destination: 'Facultad de Ingeniería',
  direction: 'to-campus',
  slot: 'morning',
  onlyFreeSeats: true,
  onlyAccessible: true,
  onlyMyFaculty: true,
};
