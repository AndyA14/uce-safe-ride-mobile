// Vista "Todas activas" del Figma (Estudiante/Rutas · Todas activas): las rutas en servicio, con buscador.
import { useMemo, type ReactNode } from 'react';

import { spacing } from '@shared/theme';
import { SearchBar } from '@shared/ui/molecules';
import { ScreenState } from '@shared/ui/organisms';
import { FadingList, ListTemplate } from '@shared/ui/templates';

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
  /** El segmentado que cambia de vista. */
  viewSwitch: ReactNode;
  bottomNav: ReactNode;
};

// Medida del Figma.
const CARDS_GAP = spacing.md; // 12

// TODO(USR-88, pantalla 4): abrir Filtrar rutas. SearchBar solo dibuja la burbuja si recibe una acción.
const noFilterAction = () => {};

export function AllRoutesView({ state, onRetry, query, onQueryChange, viewSwitch, bottomNav }: AllRoutesViewProps) {
  const routes = state.status === 'ready' ? state.data : undefined;
  const visibleRoutes = useMemo(() => filterRoutes(routes ?? [], query), [routes, query]);

  // Lo que se ve cuando no hay tarjetas.
  const renderEmpty = () => {
    // Desviación: el Figma no define la carga. Se deja el espacio vacío, como en Inicio y Mapa.
    if (state.status === 'loading') return undefined;
    if (state.status === 'error') return <ScreenState state="error" onActionPress={onRetry} />;
    return <ScreenState state="empty" {...(state.data.length === 0 ? NO_ROUTES_TEXTS : getNoResultsTexts(query))} />;
  };

  return (
    <ListTemplate
      // Cuenta todas las rutas en servicio, no solo las que coinciden con la búsqueda.
      header={<RoutesHeader overline={formatRoutesOverline(routes?.length)} title="Rutas en servicio" />}
      search={
        <SearchBar
          placeholder="Buscar ruta o parada"
          value={query}
          onChangeText={onQueryChange}
          onFilterPress={noFilterAction}
        />
      }
      filters={viewSwitch}
      list={
        <FadingList
          data={visibleRoutes}
          keyExtractor={(route) => route.id}
          renderItem={({ item }) => <RouteListCard route={item} />}
          itemGap={CARDS_GAP}
          ListEmptyComponent={renderEmpty()}
        />
      }
      bottomNav={bottomNav}
    />
  );
}
