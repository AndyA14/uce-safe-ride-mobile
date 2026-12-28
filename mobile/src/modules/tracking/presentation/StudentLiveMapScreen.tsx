// Pantalla Estudiante/Mapa en vivo del Figma (pestaña 2 del estudiante): el bus en el mapa
// y su llegada a la parada. Recibe la fuente de datos y la BottomNav desde app/.
import { useRef, type ReactNode } from 'react';
import { View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { IconButton } from '@shared/ui/atoms';
import { SearchBar } from '@shared/ui/molecules';
import { BusMarker, MapView, StopMarker, UserDot, type MapViewHandle } from '@shared/ui/organisms';
import { MapPanelTemplate, useMapPanelPadding } from '@shared/ui/templates';

import type { LiveTripSource } from '../application/LiveTripSource';
import { insertBusInPath } from '../domain/routeGeometry';
import { ArrivalPanel, ArrivalPanelHeader } from './ArrivalPanel';
import { useLiveTrip } from './useLiveTrip';

export type StudentLiveMapScreenProps = {
  source: LiveTripSource;
  bottomNav: ReactNode;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CONTROLS_GAP = spacing.lg; // 16: entre el buscador y los botones
const BUTTONS_GAP = 10; // no hay token para 10

// El Figma no define todavía qué hacen los filtros. SearchBar solo dibuja su burbuja si recibe una acción.
const noFilterAction = () => {};

export function StudentLiveMapScreen({ source, bottomNav }: StudentLiveMapScreenProps) {
  const { colors } = useTheme();
  const trip = useLiveTrip(source);
  const mapRef = useRef<MapViewHandle>(null);
  const mapPadding = useMapPanelPadding();

  // No está en el Figma: hasta el primer dato, solo el fondo. Con datos de ejemplo no llega a verse;
  // con los reales harán falta los estados de carga y de error.
  if (!trip) return <View style={{ flex: 1, backgroundColor: colors.bg.app }} />;

  return (
    <MapPanelTemplate
      map={
        <MapView
          ref={mapRef}
          // El trazado y no el bus: así la vista no se mueve con cada posición.
          coordinates={trip.route.path}
          viewPadding={mapPadding}
          route={insertBusInPath(trip.route.path, trip.bus.coordinate)}
        >
          {trip.stops.map((stop) => (
            <StopMarker key={stop.id} coordinate={stop.coordinate} type={stop.isMine ? 'mine' : 'default'} />
          ))}
          <UserDot coordinate={trip.userLocation} />
          <BusMarker coordinate={trip.bus.coordinate} heading={trip.bus.heading} />
        </MapView>
      }
      controls={
        // box-none: el mapa se puede mover también en el espacio libre junto a los botones.
        <View pointerEvents="box-none" style={{ gap: CONTROLS_GAP }}>
          {/* Buscar no hace nada todavía: el Figma no lo define en esta pantalla. */}
          <SearchBar placeholder="¿A dónde vas hoy?" onFilterPress={noFilterAction} />
          <View style={{ alignSelf: 'flex-end', gap: BUTTONS_GAP }}>
            {/* Sin acción: el Figma no define qué hace "layers". */}
            <IconButton icon="layers" accessibilityLabel="Capas del mapa" />
            <IconButton
              icon="locate-fixed"
              accessibilityLabel="Centrar en mi ubicación"
              onPress={() => mapRef.current?.centerOn(trip.userLocation)}
            />
          </View>
        </View>
      }
      sheetPeek={<ArrivalPanelHeader trip={trip} />}
      sheet={<ArrivalPanel trip={trip} />}
      bottomNav={bottomNav}
    />
  );
}
