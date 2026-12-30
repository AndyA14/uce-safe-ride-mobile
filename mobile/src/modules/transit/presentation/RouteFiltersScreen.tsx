// Pantalla "Filtrar rutas" del Figma (Estudiante/Filtrar rutas): elige qué rutas se ven en "Todas activas".
// Recibe la fuente de datos y la navegación desde app/.
import { useMemo, useState } from 'react';
import { Text, View } from 'react-native';

import { useLayout, useTheme } from '@shared/theme';
import { Button, Chip, type IconName } from '@shared/ui/atoms';
import { InputField, ListItem, SegmentedControl, type SegmentedControlOption } from '@shared/ui/molecules';
import { TopBar } from '@shared/ui/organisms';
import { FormTemplate } from '@shared/ui/templates';

import type { RouteListSource } from '../application/RouteListSource';
import { applyRouteFilters, INITIAL_ROUTE_FILTERS, type DepartureSlot, type RouteFilters } from '../domain/routeFilters';
import type { RouteDirection } from '../domain/routeSummary';
import { formatApplyLabel, formatFaculty } from './routeFilterFormat';
import { getRouteFilterSpacing, getRouteFilterWidths, ROUTE_FILTER_SAVINGS } from './routeFilterLayout';
import { useRouteList } from './useRouteList';

export type RouteFiltersScreenProps = {
  routeListSource: RouteListSource;
  /** La facultad del perfil del estudiante. */
  studentFaculty: string;
  /** Los filtros ya aplicados. Por defecto, los que muestra el Figma. */
  initialFilters?: RouteFilters;
  onBack: () => void;
  onApply: (filters: RouteFilters) => void;
};

const DIRECTION_OPTIONS: SegmentedControlOption<RouteDirection>[] = [
  { value: 'to-campus', label: 'Ida' },
  { value: 'from-campus', label: 'Vuelta' },
];

const SLOT_OPTIONS: { value: DepartureSlot; label: string; icon: IconName }[] = [
  { value: 'morning', label: 'Mañana', icon: 'sun' },
  { value: 'afternoon', label: 'Tarde', icon: 'clock' },
  { value: 'evening', label: 'Noche', icon: 'moon' },
];

// Overline tiene interlineado 12 con letra 13: en Android recorta los trazos bajos (la "y").
// Mismo arreglo que StatTile: no cambia el diseño.
const OVERLINE_CLIP_FIX = 4;

export function RouteFiltersScreen({
  routeListSource,
  studentFaculty,
  initialFilters = INITIAL_ROUTE_FILTERS,
  onBack,
  onApply,
}: RouteFiltersScreenProps) {
  const { colors, typography, radius, elevation } = useTheme();
  const { width } = useLayout();
  const { state } = useRouteList(routeListSource);
  const [filters, setFilters] = useState(initialFilters);
  const change = (changes: Partial<RouteFilters>) => setFilters((current) => ({ ...current, ...changes }));

  // Desviación: el Figma no define la carga ni el error. El botón va sin número y la lista muestra el error.
  const routes = state.status === 'ready' ? state.data : undefined;
  const count = useMemo(
    () => (routes ? applyRouteFilters(routes, filters, studentFaculty).length : undefined),
    [routes, filters, studentFaculty],
  );

  const { chipsGap, rowPaddingHorizontal } = getRouteFilterWidths(width);

  const renderBlocks = (density: number) => {
    const { cardPadding, fieldsGap, optionsGap, rowPadding } = getRouteFilterSpacing(density);
    const rowPaddings = { paddingVertical: rowPadding, paddingHorizontal: rowPaddingHorizontal };
    return [
      <View
        key="places"
        style={{
          padding: cardPadding,
          gap: fieldsGap,
          borderRadius: radius.xl,
          backgroundColor: colors.bg.surface,
          ...elevation.elevation1,
        }}
      >
        <InputField
          label="Origen aproximado"
          icon="circle-dot"
          value={filters.origin}
          onChangeText={(origin) => change({ origin })}
          autoCorrect={false}
          returnKeyType="done"
        />
        {/* Desviación: el Figma lo dibuja con foco, como ejemplo. Aquí el foco sale al tocarlo. */}
        <InputField
          label="Destino"
          icon="map-pin"
          value={filters.destination}
          onChangeText={(destination) => change({ destination })}
          autoCorrect={false}
          returnKeyType="done"
        />
      </View>,
      <View key="options" style={{ gap: optionsGap }}>
        <Text
          accessibilityRole="header"
          style={[
            typography.overline,
            { color: colors.text.muted, paddingBottom: OVERLINE_CLIP_FIX, marginBottom: -OVERLINE_CLIP_FIX },
          ]}
        >
          Sentido y horario
        </Text>
        <SegmentedControl
          options={DIRECTION_OPTIONS}
          value={filters.direction}
          onChange={(direction) => change({ direction })}
        />
        {/* flexWrap no está en el Figma: con letra grande, un chip pasa a otra línea en vez de cortarse. */}
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', columnGap: chipsGap, rowGap: optionsGap }}>
          {SLOT_OPTIONS.map(({ value, label, icon }) => (
            <Chip
              key={value}
              label={label}
              icon={icon}
              selected={filters.slot === value}
              // Desviación: tocar el elegido lo quita y vale cualquier horario. El Figma no lo define.
              onPress={() => change({ slot: filters.slot === value ? null : value })}
            />
          ))}
        </View>
        <ListItem
          icon="armchair"
          title="Solo buses con asientos libres"
          description="Oculta los buses llenos"
          switchValue={filters.onlyFreeSeats}
          onSwitchChange={(onlyFreeSeats) => change({ onlyFreeSeats })}
          {...rowPaddings}
        />
        <ListItem
          icon="user-check"
          title="Accesible"
          description="Rampa y asientos preferentes"
          switchValue={filters.onlyAccessible}
          onSwitchChange={(onlyAccessible) => change({ onlyAccessible })}
          {...rowPaddings}
        />
        <ListItem
          icon="map-pin"
          title="Pasa por mi facultad"
          description={formatFaculty(studentFaculty)}
          switchValue={filters.onlyMyFaculty}
          onSwitchChange={(onlyMyFaculty) => change({ onlyMyFaculty })}
          {...rowPaddings}
        />
      </View>,
    ];
  };

  return (
    <FormTemplate
      topBar={<TopBar variant="back" title="Filtrar rutas" onBackPress={onBack} />}
      renderBlocks={renderBlocks}
      blockSavings={ROUTE_FILTER_SAVINGS}
      action={
        <Button label={formatApplyLabel(count)} icon="route" disabled={count === 0} onPress={() => onApply(filters)} />
      }
    />
  );
}
