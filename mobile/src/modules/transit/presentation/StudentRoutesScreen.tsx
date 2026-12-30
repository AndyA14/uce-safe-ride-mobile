// Pantalla de Rutas del estudiante: una sola, con las vistas "Para ti" y "Todas activas" del Figma.
// Recibe las fuentes de datos y la BottomNav desde app/.
import { useState, type ReactNode } from 'react';

import { SegmentedControl, type SegmentedControlOption } from '@shared/ui/molecules';

import type { ForYouRoutesSource } from '../application/ForYouRoutesSource';
import type { RouteListSource } from '../application/RouteListSource';
import type { RouteFilters } from '../domain/routeFilters';
import { AllRoutesView } from './AllRoutesView';
import { ForYouView } from './ForYouView';
import { useForYouRoutes } from './useForYouRoutes';
import { useRouteList } from './useRouteList';

export type StudentRoutesScreenProps = {
  forYouSource: ForYouRoutesSource;
  routeListSource: RouteListSource;
  /** La facultad del perfil del estudiante. */
  studentFaculty: string;
  /** Filtros de "Todas activas". Sin ellos se ven todas las rutas. */
  filters?: RouteFilters;
  /** Abre Filtrar rutas. */
  onFilterPress: () => void;
  /** Abre el detalle de una ruta. */
  onRoutePress: (routeId: string) => void;
  /** Abre las paradas de una ruta. */
  onRouteStopsPress: (routeId: string) => void;
  bottomNav: ReactNode;
};

type RoutesView = 'for-you' | 'all';

const VIEW_OPTIONS: SegmentedControlOption<RoutesView>[] = [
  { value: 'for-you', label: 'Para ti' },
  { value: 'all', label: 'Todas activas' },
];

export function StudentRoutesScreen({
  forYouSource,
  routeListSource,
  studentFaculty,
  filters,
  onFilterPress,
  onRoutePress,
  onRouteStopsPress,
  bottomNav,
}: StudentRoutesScreenProps) {
  // Se abre en "Para ti", como en el Figma desde el buscador del mapa.
  const [view, setView] = useState<RoutesView>('for-you');
  // Los datos y la búsqueda viven aquí para no perderse al cambiar de vista.
  const forYou = useForYouRoutes(forYouSource);
  const routeList = useRouteList(routeListSource);
  const [query, setQuery] = useState('');

  const viewSwitch = <SegmentedControl options={VIEW_OPTIONS} value={view} onChange={setView} />;

  return view === 'for-you' ? (
    <ForYouView
      state={forYou.state}
      onRetry={forYou.retry}
      onShowAll={() => setView('all')}
      onRoutePress={onRoutePress}
      onRouteStopsPress={onRouteStopsPress}
      viewSwitch={viewSwitch}
      bottomNav={bottomNav}
    />
  ) : (
    <AllRoutesView
      state={routeList.state}
      onRetry={routeList.retry}
      query={query}
      onQueryChange={setQuery}
      filters={filters}
      studentFaculty={studentFaculty}
      onFilterPress={onFilterPress}
      onRoutePress={onRoutePress}
      viewSwitch={viewSwitch}
      bottomNav={bottomNav}
    />
  );
}
