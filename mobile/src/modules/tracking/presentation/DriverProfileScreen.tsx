// Pantalla "Perfil del conductor" del Figma (Estudiante/Perfil del conductor): quién conduce, su viaje de hoy y una
// reseña. Recibe la fuente de datos y la navegación desde app/.
import { Text, View } from 'react-native';

import { useTheme } from '@shared/theme';
import { Button, Icon, IconButton } from '@shared/ui/atoms';
import { ListItem } from '@shared/ui/molecules';
import { DRIVER_CARD_SAVINGS, DriverCard, ScreenState, TopBar, TripCard } from '@shared/ui/organisms';
import { MessageTemplate, ProfileTemplate } from '@shared/ui/templates';

import type { DriverProfileSource } from '../application/DriverProfileSource';
import type { RouteDetail } from '../domain/routeDetail';
import {
  formatBusWithPlate,
  formatDriverDetail,
  formatReview,
  formatSeats,
  NO_PROFILE_TEXTS,
  PRIVACY_NOTE,
} from './driverProfileFormat';
import { getCurrentBusBadge } from './tripStatusFormat';
import { useDriverProfile } from './useDriverProfile';

export type DriverProfileScreenProps = {
  source: DriverProfileSource;
  routeId: string;
  busNumber: string;
  onBack: () => void;
  /** Abre Paradas de la ruta. */
  onStopsPress: () => void;
  /** Abre la pestaña Mapa. */
  onMapPress: () => void;
};

const TITLE = 'Tu conductor';
// Medidas del Figma, sin token.
const PRIVACY_GAP = 6;
const PRIVACY_ICON_SIZE = 14;
const REVIEW_PADDING = 14;
// Mínimo propio, para pantallas bajas: la fila baja de 84 a 72.
const REVIEW_PADDING_MIN = 8;
const REVIEW_SAVINGS = 2 * (REVIEW_PADDING - REVIEW_PADDING_MIN);
// Overline tiene interlineado 12 con letra 13: en Android recorta los trazos bajos (la "y"). No cambia el diseño.
const OVERLINE_CLIP_FIX = 4;

export function DriverProfileScreen({
  source,
  routeId,
  busNumber,
  onBack,
  onStopsPress,
  onMapPress,
}: DriverProfileScreenProps) {
  const { colors } = useTheme();
  const profile = useDriverProfile(source, routeId, busNumber);

  // No está en el Figma: hasta el primer dato, solo el fondo, como en Detalle de ruta.
  if (profile === undefined) return <View style={{ flex: 1, backgroundColor: colors.bg.app }} />;

  if (profile === null) {
    return (
      <MessageTemplate
        topBar={<TopBar variant="back" title={TITLE} onBackPress={onBack} />}
        message={<ScreenState state="empty" {...NO_PROFILE_TEXTS} />}
      />
    );
  }

  const { recentReview } = profile;

  return (
    <ProfileTemplate
      topBar={
        <TopBar
          variant="back"
          title={TITLE}
          onBackPress={onBack}
          // TODO: reportar al conductor. En el Figma la bandera no navega a ninguna pantalla.
          action={<IconButton icon="flag" accessibilityLabel="Reportar al conductor" />}
        />
      }
      cardSavings={DRIVER_CARD_SAVINGS}
      renderCard={(density) => (
        <DriverCard
          name={profile.name}
          // Sin calificaciones, DriverCard no muestra el promedio.
          rating={profile.averageRating ?? NaN}
          reviewCount={profile.reviewCount}
          detail={formatDriverDetail(profile)}
          verified={profile.isVerified}
          density={density}
        />
      )}
      blockSavings={recentReview ? REVIEW_SAVINGS : 0}
      renderBlocks={(density) => [
        <SectionTitle key="title" label="Hoy conduce" />,
        <CurrentTripCard key="trip" route={profile.currentRoute} onPress={onStopsPress} />,
        <PrivacyNote key="privacy" />,
        ...(recentReview
          ? [
              <ListItem
                key="review"
                icon="star"
                title="Reseña reciente"
                description={formatReview(recentReview)}
                paddingVertical={REVIEW_PADDING_MIN + (REVIEW_PADDING - REVIEW_PADDING_MIN) * density}
              />,
            ]
          : []),
      ]}
      action={<Button icon="map" label="Ver bus en el mapa" onPress={onMapPress} />}
    />
  );
}

function SectionTitle({ label }: { label: string }) {
  const { colors, typography } = useTheme();
  return (
    <Text
      accessibilityRole="header"
      style={[
        typography.overline,
        { color: colors.text.muted, paddingBottom: OVERLINE_CLIP_FIX, marginBottom: -OVERLINE_CLIP_FIX },
      ]}
    >
      {label}
    </Text>
  );
}

function CurrentTripCard({ route, onPress }: { route: RouteDetail; onPress: () => void }) {
  const { trip } = route;
  const status = getCurrentBusBadge(route);
  return (
    <TripCard
      line={trip.route.line}
      lineLabel={trip.route.label}
      title={route.routeName}
      statusLabel={status.label}
      statusTone={status.tone}
      originStop={trip.stops[0].name}
      destinationStop={trip.stops[trip.stops.length - 1].name}
      // Los que faltan para la parada del estudiante, como en Detalle de ruta.
      etaMinutes={trip.arrival.etaMinutes}
      etaUnit="min"
      departureTime={route.departureTime}
      seatsTaken={route.seatsTaken}
      seatsTotal={route.seatsTotal}
      seatsLabel={formatSeats(route)}
      busNumber={formatBusWithPlate(route)}
      onPress={onPress}
    />
  );
}

function PrivacyNote() {
  const { colors, typography } = useTheme();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: PRIVACY_GAP }}>
      <Icon name="lock" size={PRIVACY_ICON_SIZE} color={colors.text.muted} />
      <Text style={[typography.caption, { flex: 1, color: colors.text.muted }]}>{PRIVACY_NOTE}</Text>
    </View>
  );
}
