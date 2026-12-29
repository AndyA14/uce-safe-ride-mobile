// Pantalla Estudiante/Rutas · Todas activas del Figma: las rutas en servicio, con buscador.
// Recibe la fuente de datos y la BottomNav desde app/.
import { useMemo, useState, type ReactNode } from 'react';
import { Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { SearchBar, SegmentedControl, type SegmentedControlOption } from '@shared/ui/molecules';
import { ScreenState } from '@shared/ui/organisms';
import { FadingList, ListTemplate } from '@shared/ui/templates';

import type { RouteListSource } from '../application/RouteListSource';
import { filterRoutes } from '../domain/routeSearch';
import { RouteListCard } from './RouteListCard';
import { formatRoutesOverline, getNoResultsTexts, NO_ROUTES_TEXTS } from './routeListFormat';
import { useRouteList } from './useRouteList';

export type StudentRoutesScreenProps = {
  source: RouteListSource;
  bottomNav: ReactNode;
};

type RoutesView = 'for-you' | 'all';

const VIEW_OPTIONS: SegmentedControlOption<RoutesView>[] = [
  { value: 'for-you', label: 'Para ti' },
  { value: 'all', label: 'Todas activas' },
];

// Medidas del Figma.
const HEADER_GAP = spacing.xs; // 4
const CARDS_GAP = spacing.md; // 12
// No está en el Figma: tope del título con la letra grande del sistema, el mismo de Inicio.
const HEADER_MAX_FONT_SCALE = 1.2;

// TODO(USR-88, pantalla 4): abrir Filtrar rutas. SearchBar solo dibuja la burbuja si recibe una acción.
const noFilterAction = () => {};

export function StudentRoutesScreen({ source, bottomNav }: StudentRoutesScreenProps) {
  const { colors, typography } = useTheme();
  const { state, retry } = useRouteList(source);
  const [query, setQuery] = useState('');
  // Desviación temporal: en el Figma, desde el mapa se llega a "Para ti" (pantalla 2). Mientras no exista,
  // se abre en "Todas activas".
  const [view, setView] = useState<RoutesView>('all');

  const routes = state.status === 'ready' ? state.routes : undefined;
  const visibleRoutes = useMemo(() => filterRoutes(routes ?? [], query), [routes, query]);

  // Lo que se ve cuando no hay tarjetas.
  const renderEmpty = () => {
    // Desviación: el Figma no define la carga. Se deja el espacio vacío, como en Inicio y Mapa.
    if (state.status === 'loading') return undefined;
    if (state.status === 'error') return <ScreenState state="error" onActionPress={retry} />;
    return <ScreenState state="empty" {...(state.routes.length === 0 ? NO_ROUTES_TEXTS : getNoResultsTexts(query))} />;
  };

  return (
    <ListTemplate
      header={
        <View style={{ gap: HEADER_GAP }}>
          <Text
            maxFontSizeMultiplier={HEADER_MAX_FONT_SCALE}
            style={[typography.overline, { color: colors.text.muted }]}
          >
            {/* Cuenta todas las rutas en servicio, no solo las que coinciden con la búsqueda. */}
            {formatRoutesOverline(routes?.length)}
          </Text>
          <Text
            accessibilityRole="header"
            maxFontSizeMultiplier={HEADER_MAX_FONT_SCALE}
            style={[typography.displayLarge, { color: colors.text.primary }]}
          >
            Rutas en servicio
          </Text>
        </View>
      }
      search={
        <SearchBar
          placeholder="Buscar ruta o parada"
          value={query}
          onChangeText={setQuery}
          onFilterPress={noFilterAction}
        />
      }
      filters={<SegmentedControl options={VIEW_OPTIONS} value={view} onChange={setView} />}
      list={
        // TODO(USR-88, pantalla 2): contenido de "Para ti". Hasta entonces queda vacío.
        view === 'all' ? (
          <FadingList
            data={visibleRoutes}
            keyExtractor={(route) => route.id}
            renderItem={({ item }) => <RouteListCard route={item} />}
            itemGap={CARDS_GAP}
            ListEmptyComponent={renderEmpty()}
          />
        ) : null
      }
      bottomNav={bottomNav}
    />
  );
}
