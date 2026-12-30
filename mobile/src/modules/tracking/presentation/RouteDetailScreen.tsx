// Pantalla "Detalle de ruta" del Figma (Estudiante/Detalle de ruta): el mapa con el bus, los datos del viaje y sus
// paradas. Recibe la fuente de datos y la navegación desde app/.
import { useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing, useTheme } from '@shared/theme';
import { Badge, Button, Icon, IconButton, RouteBadge, type IconName } from '@shared/ui/atoms';
import { StopTimelineItem } from '@shared/ui/molecules';
import {
  BusMarker,
  MapView,
  RouteMenuOverlay,
  ScreenState,
  StopMarker,
  TopBar,
  TripCard,
} from '@shared/ui/organisms';
import { HeroDetailTemplate, MessageTemplate } from '@shared/ui/templates';

import type { RouteDetailSource } from '../application/RouteDetailSource';
import type { LiveTrip } from '../domain/liveTrip';
import type { RouteDetail } from '../domain/routeDetail';
import { insertBusInPath } from '../domain/routeGeometry';
import {
  formatReserveLabel,
  formatRouteStopDetail,
  formatRouteTitle,
  getRouteFacts,
  getStopsLabel,
  NO_DETAIL_TEXTS,
} from './routeDetailFormat';
import { getTripStatusBadge } from './tripStatusFormat';
import { useRouteDetail } from './useRouteDetail';

export type RouteDetailScreenProps = {
  source: RouteDetailSource;
  routeId: string;
  onBack: () => void;
  /** Abre Perfil del conductor del bus en vivo. */
  onDriverPress: (busNumber: string) => void;
  /** Abre Paradas de la ruta. */
  onStopsPress: () => void;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const HEADER_GAP = spacing.sm; // 8
const FACTS_GAP = 14; // no hay token para 14
const FACT_GAP = 5; // no hay token para 5
const FACT_ICON_SIZE = 16;
// No está en el Figma: si los datos no caben en una línea (letra grande), pasan a otra.
const FACTS_ROW_GAP = spacing.xs; // 4
// Desviación: el bus mide 56, el tamaño menor del Figma, y no 72. Aquí se ve toda la ruta y con 72 la taparía.
const BUS_SIZE = 56;
const MAP_AIR = spacing.md; // 12
const PRESSED_OPACITY = 0.85;
// La fila de datos mide 18 de alto: así se puede tocar en 34, sin llegar al título ni al recorrido.
const FACTS_HIT_SLOP = { top: 8, bottom: 8 };

export function RouteDetailScreen({ source, routeId, onBack, onDriverPress, onStopsPress }: RouteDetailScreenProps) {
  const { colors } = useTheme();
  const detail = useRouteDetail(source, routeId);
  const [isMenuVisible, setIsMenuVisible] = useState(false);
  const closeMenu = () => setIsMenuVisible(false);

  // No está en el Figma: hasta el primer dato, solo el fondo, como en Mapa en vivo.
  if (detail === undefined) return <View style={{ flex: 1, backgroundColor: colors.bg.app }} />;

  if (detail === null) {
    return (
      <MessageTemplate
        topBar={<TopBar variant="back" title="Detalle de ruta" onBackPress={onBack} />}
        message={<ScreenState state="empty" {...NO_DETAIL_TEXTS} />}
      />
    );
  }

  return (
    <>
      <HeroDetailTemplate
        hero={<RouteMap trip={detail.trip} />}
        controls={
          <View pointerEvents="box-none" style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
            <IconButton icon="chevron-left" accessibilityLabel="Volver" onPress={onBack} />
            <IconButton icon="ellipsis" accessibilityLabel="Más opciones" onPress={() => setIsMenuVisible(true)} />
          </View>
        }
        blocks={[
          <Header key="header" detail={detail} onFactsPress={() => onDriverPress(detail.trip.busNumber)} />,
          <Stops key="stops" trip={detail.trip} onPress={onStopsPress} />,
        ]}
        action={
          // TODO: abrir Reservar con saldo cuando exista (es otra tarea).
          <Button variant="accent" icon="ticket" label={formatReserveLabel(detail.seatToReserve)} />
        }
      />
      <RouteMenuOverlay
        visible={isMenuVisible}
        onClose={closeMenu}
        tripCard={<MenuTripCard detail={detail} />}
        // TODO: favorita, recordatorio y compartir todavía no existen y solo cierran el menú.
        onFavorite={closeMenu}
        onReminder={closeMenu}
        onViewStops={() => {
          closeMenu();
          onStopsPress();
        }}
        onShare={closeMenu}
      />
    </>
  );
}

// Fijo: se ve toda la ruta y sus gestos no compiten con el desplazamiento de la pantalla. Para moverlo está Mapa en vivo.
function RouteMap({ trip }: { trip: LiveTrip }) {
  const insets = useSafeAreaInsets();
  return (
    <MapView
      interactive={false}
      coordinates={trip.route.path}
      // La ruta no queda debajo de la barra de estado. Los botones van en las esquinas y no la tapan.
      viewPadding={{ top: insets.top + MAP_AIR, bottom: MAP_AIR }}
      route={insertBusInPath(trip.route.path, trip.bus.coordinate)}
    >
      {trip.stops.filter(({ isOnMap }) => isOnMap).map((stop) => (
        <StopMarker key={stop.id} coordinate={stop.coordinate} type={stop.isMine ? 'mine' : 'default'} />
      ))}
      <BusMarker coordinate={trip.bus.coordinate} heading={trip.bus.heading} size={BUS_SIZE} />
    </MapView>
  );
}

function Header({ detail, onFactsPress }: { detail: RouteDetail; onFactsPress: () => void }) {
  const { colors, typography } = useTheme();
  const { route } = detail.trip;
  const facts = getRouteFacts(detail);
  return (
    <View style={{ gap: HEADER_GAP }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: HEADER_GAP }}>
        <RouteBadge line={route.line} label={route.label} />
        <Badge {...getTripStatusBadge(detail.tripStatus)} />
      </View>
      <Text accessibilityRole="header" style={[typography.displayLarge, { color: colors.text.primary }]}>
        {formatRouteTitle(detail)}
      </Text>
      <Pressable
        onPress={onFactsPress}
        hitSlop={FACTS_HIT_SLOP}
        accessibilityRole="button"
        accessibilityLabel={[facts.duration, facts.seats, facts.bus].map((fact) => fact.accessibilityLabel).join(', ')}
        accessibilityHint="Abre Perfil del conductor"
        style={({ pressed }) => pressed && { opacity: PRESSED_OPACITY }}
      >
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', columnGap: FACTS_GAP, rowGap: FACTS_ROW_GAP }}>
          <Fact icon="clock" label={facts.duration.label} />
          <Fact icon="armchair" label={facts.seats.label} />
          <Fact icon="bus-front" label={facts.bus.label} />
        </View>
      </Pressable>
    </View>
  );
}

function Fact({ icon, label }: { icon: IconName; label: string }) {
  const { colors, typography } = useTheme();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: FACT_GAP }}>
      <Icon name={icon} size={FACT_ICON_SIZE} color={colors.text.muted} />
      <Text style={[typography.labelMedium, { color: colors.text.muted }]}>{label}</Text>
    </View>
  );
}

function Stops({ trip, onPress }: { trip: LiveTrip; onPress: () => void }) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={getStopsLabel(trip.stops, trip.arrival.etaMinutes)}
      accessibilityHint="Abre Paradas de la ruta"
      style={({ pressed }) => pressed && { opacity: PRESSED_OPACITY }}
    >
      {/* Todo el recorrido es un solo botón: las filas ya van en su etiqueta. */}
      <View importantForAccessibility="no-hide-descendants">
        {trip.stops.map((stop) => (
          <StopTimelineItem
            key={stop.id}
            state={stop.state}
            name={stop.name}
            detail={formatRouteStopDetail(stop, trip.arrival.etaMinutes)}
            time={stop.time}
          />
        ))}
      </View>
    </Pressable>
  );
}

// Desviación: la tarjeta del menú usa los datos de este viaje, no los de ejemplo del Figma (28/40 asientos).
function MenuTripCard({ detail }: { detail: RouteDetail }) {
  const { trip } = detail;
  const status = getTripStatusBadge(detail.tripStatus);
  return (
    <TripCard
      line={trip.route.line}
      lineLabel={trip.route.label}
      title={detail.routeName}
      statusLabel={status.label}
      statusTone={status.tone}
      // Los minutos son los que faltan para la parada del estudiante.
      originStop={trip.arrival.stopName}
      destinationStop={trip.stops[trip.stops.length - 1].name}
      etaMinutes={trip.arrival.etaMinutes}
      departureTime={detail.departureTime}
      seatsTaken={detail.seatsTaken}
      seatsTotal={detail.seatsTotal}
      busNumber={trip.busNumber}
    />
  );
}
