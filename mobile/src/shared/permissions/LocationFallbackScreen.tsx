import { useState } from 'react';
import { Text } from 'react-native';

import { useTheme } from '@shared/theme';
import { ListItem, SearchBar } from '@shared/ui/molecules';

import { PermissionFallbackScreen } from './PermissionFallbackScreen';

export type ManualStopOption = {
  id: string;
  name: string;
  description: string;
};

type Props = {
  stops: readonly ManualStopOption[];
  onSelectStop: (stop: ManualStopOption) => void;
  onContinueWithoutStop: () => void;
  onSettings: () => void;
};

function searchable(value: string): string {
  return value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
}

export function LocationFallbackScreen({ stops, onSelectStop, onContinueWithoutStop, onSettings }: Props) {
  const { colors, typography } = useTheme();
  const [query, setQuery] = useState('');
  const [selectedId, setSelectedId] = useState<string>();
  const search = searchable(query.trim());
  const visible = stops.filter((stop) => searchable(`${stop.name} ${stop.description}`).includes(search));
  const selected = visible.find((stop) => stop.id === selectedId) ?? visible[0];

  return (
    <PermissionFallbackScreen
      permission="location"
      title="Sin tu ubicación, igual puedes viajar"
      description="No veremos la parada más cercana ni tu llegada exacta. Puedes elegir tu parada a mano."
      alternativeTitle="Elige tu parada"
      actionLabel={selected ? `Usar parada ${selected.name}` : 'Continuar sin parada'}
      actionIcon="map-pin"
      onContinue={() => selected ? onSelectStop(selected) : onContinueWithoutStop()}
      onSettings={onSettings}
    >
      <SearchBar
        placeholder="Buscar parada o barrio"
        value={query}
        onChangeText={setQuery}
      />
      {visible.map((stop) => (
        <ListItem
          key={stop.id}
          icon="map-pin"
          title={stop.name}
          description={stop.description}
          badge={selected?.id === stop.id ? { label: 'Elegida', tone: 'info' } : undefined}
          showChevron={selected?.id !== stop.id}
          onPress={() => setSelectedId(stop.id)}
          accessibilityLabel={`${stop.name}, ${stop.description}${selected?.id === stop.id ? ', elegida' : ''}`}
        />
      ))}
      {visible.length === 0 && (
        <Text style={[typography.bodyMedium, { color: colors.text.muted }]}>
          {stops.length === 0 ? 'No hay paradas disponibles.' : 'No encontramos paradas para tu búsqueda.'}
        </Text>
      )}
    </PermissionFallbackScreen>
  );
}
