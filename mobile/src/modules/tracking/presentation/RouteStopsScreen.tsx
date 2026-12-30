// Pantalla "Paradas de la ruta" del Figma (Estudiante/Paradas de la ruta): el mapa con el bus, el sentido y las paradas
// con su hora. Recibe la fuente de datos y la navegación desde app/.
import { useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Badge, Icon, IconButton } from '@shared/ui/atoms';
import { SegmentedControl, StopTimelineItem } from '@shared/ui/molecules';
import { BusMarker, MapView, ScreenState, StopMarker, TopBar } from '@shared/ui/organisms';
import { MapListTemplate, MessageTemplate } from '@shared/ui/templates';

import type { RouteStopsSource } from '../application/RouteStopsSource';
import type { LiveTrip } from '../domain/liveTrip';
import { insertBusInPath } from '../domain/routeGeometry';
import { getApproachCoordinates, type RouteStop } from '../domain/routeStops';
import { NO_DETAIL_TEXTS } from './routeDetailFormat';
import { formatLiveBus, formatStopsTitle, formatWaitingDetail, getDirectionLabels } from './routeStopsFormat';
import { BADGE_OFFSET, getStopsMapPadding } from './routeStopsMap';
import { useRouteStops } from './useRouteStops';

export type RouteStopsScreenProps = {
  source: RouteStopsSource;
  routeId: string;
  onBack: () => void;
  /** Abre Buses de la ruta. */
  onBusesPress: () => void;
};

type Direction = 'toCampus' | 'fromCampus';

// Medidas del Figma. Las que coinciden con un token lo usan.
const REMINDER_ICON_SIZE = 14;
const REMINDER_GAP = 6;
const REMINDER_PADDING_VERTICAL = 6;
const REMINDER_PADDING_LEFT = 10;
const REMINDER_PADDING_RIGHT = spacing.md; // 12

export function RouteStopsScreen({ source, routeId, onBack, onBusesPress }: RouteStopsScreenProps) {
  const { colors } = useTheme();
  const routeStops = useRouteStops(source, routeId);
  const [direction, setDirection] = useState<Direction>('toCampus');
  // Vive aquí para no perderse al girar en "Desde la UCE", donde no hay insignia que medir.
  const [badgeWidth, setBadgeWidth] = useState<number>();

  // No está en el Figma: hasta el primer dato, solo el fondo, como en Detalle de ruta.
  if (routeStops === undefined) return <View style={{ flex: 1, backgroundColor: colors.bg.app }} />;

  if (routeStops === null) {
    return (
      <MessageTemplate
        topBar={<TopBar variant="back" title="Paradas de la ruta" onBackPress={onBack} />}
        message={<ScreenState state="empty" {...NO_DETAIL_TEXTS} />}
      />
    );
  }

  const { stops } = routeStops[direction];
  const labels = getDirectionLabels(routeStops);

  return (
    <MapListTemplate
      topBar={
        <TopBar
          variant="back"
          title={formatStopsTitle(routeStops)}
          titleLines={2}
          onBackPress={onBack}
          action={
            // TODO: en el Figma abre "Notificación ruta favorita", que está fuera de este plan.
            <IconButton
              icon="star"
              iconFill={routeStops.isFavorite ? colors.status.warning : undefined}
              accessibilityLabel="Ruta favorita"
            />
          }
        />
      }
      map={
        <StopsMap
          trip={routeStops.trip}
          isLive={direction === 'toCampus'}
          badgeWidth={badgeWidth}
          onBadgeWidth={setBadgeWidth}
          onPress={onBusesPress}
        />
      }
      selector={
        <SegmentedControl<Direction>
          options={[
            { value: 'toCampus', label: labels.toCampus },
            { value: 'fromCampus', label: labels.fromCampus },
          ]}
          value={direction}
          onChange={setDirection}
        />
      }
      rowCount={stops.length}
      renderList={(rowHeight) =>
        stops.map((stop, index) => (
          <StopRow key={stop.id} stop={stop} minHeight={index === stops.length - 1 ? 0 : rowHeight} />
        ))
      }
    />
  );
}

type StopsMapProps = {
  trip: LiveTrip;
  /** Con el bus, su insignia y el tramo recorrido. Si no, solo el trazado y las paradas. */
  isLive: boolean;
  badgeWidth: number | undefined;
  onBadgeWidth: (width: number) => void;
  onPress: () => void;
};

function StopsMap({ trip, isLive, badgeWidth, onBadgeWidth, onPress }: StopsMapProps) {
  const { path } = trip.route;
  const { bus } = trip;
  return (
    // El mapa no recibe toques (interactive={false}): los recibe toda la tarjeta.
    <Pressable accessibilityRole="button" accessibilityLabel="Ver los buses de la ruta" onPress={onPress} style={{ flex: 1 }}>
      {/* El mapa espera a la medida de la insignia, para crearse ya con su encuadre final. */}
      {badgeWidth === undefined ? null : (
        <MapView
          interactive={false}
          // Como en el Figma, se ve un tramo y no toda la ruta: en 150 de alto los marcadores se taparían entre sí.
          coordinates={getApproachCoordinates(trip.stops)}
          viewPadding={getStopsMapPadding(badgeWidth)}
          route={isLive ? insertBusInPath(path, bus.coordinate) : { coordinates: path, doneCount: 0 }}
        >
          {trip.stops.filter(({ isOnMap }) => isOnMap).map((stop) => (
            <StopMarker key={stop.id} coordinate={stop.coordinate} type={stop.isMine ? 'mine' : 'default'} />
          ))}
          {isLive ? <BusMarker coordinate={bus.coordinate} heading={bus.heading} /> : null}
        </MapView>
      )}
      {isLive ? (
        <View
          style={{ position: 'absolute', top: BADGE_OFFSET, left: BADGE_OFFSET }}
          onLayout={({ nativeEvent }) => onBadgeWidth(nativeEvent.layout.width)}
        >
          <Badge tone="success" label={formatLiveBus(trip.busNumber)} />
        </View>
      ) : null}
    </Pressable>
  );
}

function StopRow({ stop, minHeight }: { stop: RouteStop; minHeight: number }) {
  return (
    // TODO: en el Figma, tocar la parada abre "Programar recordatorio", que está fuera de este plan.
    <StopTimelineItem
      state={stop.state}
      name={stop.name}
      detail={formatWaitingDetail(stop)}
      time={stop.time}
      minHeight={minHeight}
      action={stop.isMine ? <ReminderButton /> : undefined}
    />
  );
}

function ReminderButton() {
  const { colors, typography, radius } = useTheme();
  return (
    // TODO: en el Figma abre "Programar recordatorio", que está fuera de este plan.
    <Pressable
      accessibilityRole="button"
      accessibilityLabel="Recordarme"
      style={{
        flexDirection: 'row',
        alignItems: 'center',
        gap: REMINDER_GAP,
        paddingVertical: REMINDER_PADDING_VERTICAL,
        paddingLeft: REMINDER_PADDING_LEFT,
        paddingRight: REMINDER_PADDING_RIGHT,
        borderRadius: radius.full,
        backgroundColor: colors.brand.soft,
      }}
    >
      <Icon name="bell" size={REMINDER_ICON_SIZE} color={colors.brand.primary} />
      <Text style={[typography.labelSmall, { color: colors.brand.primary }]}>Recordarme</Text>
    </Pressable>
  );
}
