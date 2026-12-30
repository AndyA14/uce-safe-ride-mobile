// Vista "Todas activas" del Figma (Estudiante/Rutas · Todas activas): las rutas en servicio, con buscador.
import { useMemo, type ReactNode } from 'react';

import { spacing } from '@shared/theme';
import { SearchBar } from '@shared/ui/molecules';
import { ScreenState } from '@shared/ui/organisms';
import { FadingList, ListTemplate } from '@shared/ui/templates';

import { applyRouteFilters, type RouteFilters } from '../domain/routeFilters';
import { filterRoutes } from '../domain/routeSearch';
import type { RouteSummary } from '../domain/routeSummary';
import { RouteListCard } from './RouteListCard';
import { formatRoutesOverline, getNoResultsTexts, NO_ROUTES_TEXTS } from './routeListFormat';
import { RoutesHeader } from './RoutesHeader';
import type { Loadable } from './useLoadable';

type AllRoutesViewProps = {
  state: Loadable<RouteSummary[]>;
  onRetry: () => void;
  query: string;
  onQueryChange: (query: string) => void;
  filters?: RouteFilters;
  studentFaculty: string;
  onFilterPress: () => void;
  onRoutePress: (routeId: string) => void;
  /** El segmentado que cambia de vista. */
  viewSwitch: ReactNode;
  bottomNav: ReactNode;
};

// Medida del Figma.
const CARDS_GAP = spacing.md; // 12

export function AllRoutesView({
  state,
  onRetry,
  query,
  onQueryChange,
  filters,
  studentFaculty,
  onFilterPress,
  onRoutePress,
  viewSwitch,
  bottomNav,
}: AllRoutesViewProps) {
  const routes = state.status === 'ready' ? state.data : undefined;
  // La búsqueda se suma a los filtros.
  const visibleRoutes = useMemo(() => {
    const allRoutes = routes ?? [];
    return filterRoutes(filters ? applyRouteFilters(allRoutes, filters, studentFaculty) : allRoutes, query);
  }, [routes, filters, studentFaculty, query]);

  // Lo que se ve cuando no hay tarjetas.
  const renderEmpty = () => {
    // Desviación: el Figma no define la carga. Se deja el espacio vacío, como en Inicio y Mapa.
    if (state.status === 'loading') return undefined;
    if (state.status === 'error') return <ScreenState state="error" onActionPress={onRetry} />;
    return <ScreenState state="empty" {...(state.data.length === 0 ? NO_ROUTES_TEXTS : getNoResultsTexts(query, Boolean(filters)))} />;
  };

  return (
    <ListTemplate
      // Cuenta todas las rutas en servicio, no solo las que coinciden con la búsqueda y los filtros.
      header={<RoutesHeader overline={formatRoutesOverline(routes?.length)} title="Rutas en servicio" />}
      search={
        <SearchBar
          placeholder="Buscar ruta o parada"
          value={query}
          onChangeText={onQueryChange}
          onFilterPress={onFilterPress}
          // Desviación: el Figma no define cómo se ve que hay filtros activos. Solo lo dice el lector de pantalla.
          filterAccessibilityLabel={filters ? 'Filtros, hay filtros activos' : undefined}
        />
      }
      filters={viewSwitch}
      list={
        <FadingList
          data={visibleRoutes}
          keyExtractor={(route) => route.id}
          renderItem={({ item }) => <RouteListCard route={item} onPress={() => onRoutePress(item.id)} />}
          itemGap={CARDS_GAP}
          ListEmptyComponent={renderEmpty()}
        />
      }
      bottomNav={bottomNav}
    />
  );
}
