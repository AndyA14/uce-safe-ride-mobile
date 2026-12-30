// Tarjeta "ruta-con-foto" del Figma: franja de foto y, debajo, la TripCard de la ruta.
import { Pressable, View, type ViewStyle } from 'react-native';

import { useLayout, useTheme } from '@shared/theme';
import { Icon, type BadgeTone } from '@shared/ui/atoms';
import { TripCard } from '@shared/ui/organisms';

import type { RouteStatus, RouteSummary } from '../domain/routeSummary';

// Medidas del Figma, sin token.
const PHOTO_HEIGHT = 64;
// No está en el Figma: en horizontal la foto es más baja, para que la tarjeta se vea completa sobre la BottomNav
// también si sus datos ocupan 2 líneas (200 de unos 224, y el desvanecimiento tapa 16).
const PHOTO_HEIGHT_LANDSCAPE = 40;
const PLACEHOLDER_ICON_SIZE = 24; // el mismo de PlacesCarousel

const STATUS_LOOK: Record<RouteStatus, { label: string; tone: BadgeTone }> = {
  'on-time': { label: 'A tiempo', tone: 'success' },
};

export function RouteListCard({ route, onPress }: { route: RouteSummary; onPress: () => void }) {
  const { colors, radius } = useTheme();
  const { isLandscape } = useLayout();
  const status = STATUS_LOOK[route.status];

  const cardStyle: ViewStyle = {
    // Medidas del Figma: el contenedor tiene radio 20 y recorta; la TripCard conserva su radio 28, borde y sombra.
    borderRadius: radius.lg, // 20
    overflow: 'hidden',
    backgroundColor: colors.bg.surface,
  };

  // Desviación: en el Figma son fotos reales, que el backend no entrega. Va el recuadro neutro de PlacesCarousel.
  const photoStyle: ViewStyle = {
    height: isLandscape ? PHOTO_HEIGHT_LANDSCAPE : PHOTO_HEIGHT,
    backgroundColor: colors.bg.surfaceAlt,
    alignItems: 'center',
    justifyContent: 'center',
  };

  return (
    <View style={cardStyle}>
      {/* Se toca como el resto de la tarjeta. Oculto al lector de pantalla: la TripCard ya dice todo y es el botón. */}
      <Pressable
        onPress={onPress}
        accessible={false}
        style={photoStyle}
        accessibilityElementsHidden
        importantForAccessibility="no-hide-descendants"
      >
        <Icon name="map-pin" size={PLACEHOLDER_ICON_SIZE} color={colors.text.muted} />
      </Pressable>
      <TripCard
        line={route.line}
        lineLabel={route.lineCode}
        title={route.name}
        statusLabel={status.label}
        statusTone={status.tone}
        originStop={route.origin}
        destinationStop={route.destination}
        etaMinutes={route.etaMinutes}
        departureTime={route.departureTime}
        seatsTaken={route.seatsTaken}
        seatsTotal={route.seatsTotal}
        busNumber={route.busNumber}
        onPress={onPress}
      />
    </View>
  );
}
