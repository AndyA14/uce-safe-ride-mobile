// Vista "Para ti" del Figma (Estudiante/Rutas · Para ti): las rutas más usadas y la recomendada.
import { LinearGradient } from 'expo-linear-gradient';
import type { ReactNode } from 'react';
import { ScrollView, Text, View } from 'react-native';

import { spacing, useLayout, useTheme } from '@shared/theme';
import { Icon, IconButton, type IconName } from '@shared/ui/atoms';
import { RouteCardCompact, ScreenState, TripCard } from '@shared/ui/organisms';
import { DashboardTemplate } from '@shared/ui/templates';

import type { ForYouRoutes, RouteRecommendation, RouteUsageSummary } from '../domain/forYouRoutes';
import { formatFreeSeats, formatUsage, NO_FOR_YOU_TEXTS } from './forYouFormat';
import { getForYouDestination } from './forYouNavigation';
import { formatRoutesOverline } from './routeListFormat';
import { RoutesHeader } from './RoutesHeader';
import type { Loadable } from './useLoadable';

type ForYouViewProps = {
  state: Loadable<ForYouRoutes>;
  onRetry: () => void;
  /** Cambia a "Todas activas". */
  onShowAll: () => void;
  /** Abre el detalle de una ruta. */
  onRoutePress: (routeId: string) => void;
  /** Abre las paradas de una ruta. */
  onRouteStopsPress: (routeId: string) => void;
  /** El segmentado que cambia de vista. */
  viewSwitch: ReactNode;
  bottomNav: ReactNode;
};

// Medidas del Figma. Las que coinciden con un token lo usan. La separación entre bloques la pone DashboardTemplate.
const SCREEN_MARGIN = spacing.xl; // 24: el margen lateral que las plantillas ponen a los bloques
const ASSISTANT_BUTTON_SIZE = 48;
const SECTION_GAP = 10; // no hay token para 10
const SECTION_TITLE_GAP = 6; // no hay token para 6
const SECTION_ICON_SIZE = 14;
const CARDS_GAP = spacing.md; // 12
// No está en el Figma: en horizontal, si el carrusel se desliza, se desvanece a la derecha. También es el espacio
// final del contenido, para que al llegar al final no tape la última tarjeta.
const CAROUSEL_FADE_WIDTH = spacing.xl; // 24
// En horizontal el carrusel solo pasa 16 de su columna a la izquierda, para no cortar la sombra de la primera tarjeta.
const LANDSCAPE_BLEED = spacing.lg;
// Lo que sobresale la sombra de las tarjetas (elevation2: 8 hacia abajo y desenfoque 32).
const SHADOW_TOP = 24;
const SHADOW_BOTTOM = 40;
// Overline tiene interlineado 12 con letra 13: en Android recorta los trazos bajos (la "p").
// Mismo arreglo que StatTile: no cambia el diseño.
const OVERLINE_CLIP_FIX = 4;

export function ForYouView({
  state,
  onRetry,
  onShowAll,
  onRoutePress,
  onRouteStopsPress,
  viewSwitch,
  bottomNav,
}: ForYouViewProps) {
  const { isLandscape } = useLayout();

  const renderContent = () => {
    // Desviación: el Figma no define la carga, el error ni el vacío. La carga deja el espacio vacío, como en el resto.
    if (state.status === 'loading') return null;
    if (state.status === 'error') return <ScreenState state="error" onActionPress={onRetry} />;
    const { mostUsed, recommended } = state.data;
    if (mostUsed.length === 0 && !recommended) {
      return <ScreenState state="empty" {...NO_FOR_YOU_TEXTS} onActionPress={onShowAll} />;
    }
    // Una sección sin datos no se muestra.
    return [
      mostUsed.length > 0 ? (
        <MostUsedSection
          key="most-used"
          routes={mostUsed}
          onRoutePress={onRoutePress}
          onRouteStopsPress={onRouteStopsPress}
        />
      ) : null,
      recommended ? <RecommendedSection key="recommended" route={recommended} onRoutePress={onRoutePress} /> : null,
    ];
  };

  return (
    <DashboardTemplate
      // Desviación: el Figma no define horizontal. Las secciones van apiladas a la derecha, como en "Todas activas".
      splitLandscape
      topBar={
        <View style={{ paddingHorizontal: isLandscape ? 0 : SCREEN_MARGIN }}>
          <RoutesHeader
            overline={formatRoutesOverline()}
            title="¿A dónde vamos?"
            action={
              // TODO: abrir el asistente de rutas cuando exista su pantalla (es otra tarea).
              <IconButton
                icon="sparkles"
                variant="accent"
                size={ASSISTANT_BUTTON_SIZE}
                accessibilityLabel="Asistente de rutas"
              />
            }
          />
        </View>
      }
      hero={viewSwitch}
      mainCard={renderContent()}
      bottomNav={bottomNav}
    />
  );
}

function SectionTitle({ label, icon }: { label: string; icon?: IconName }) {
  const { colors, typography } = useTheme();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: SECTION_TITLE_GAP }}>
      {icon ? <Icon name={icon} size={SECTION_ICON_SIZE} color={colors.text.primary} /> : null}
      <Text
        accessibilityRole="header"
        style={[
          typography.overline,
          {
            flexShrink: 1,
            color: colors.text.muted,
            paddingBottom: OVERLINE_CLIP_FIX,
            marginBottom: -OVERLINE_CLIP_FIX,
          },
        ]}
      >
        {label}
      </Text>
    </View>
  );
}

type MostUsedSectionProps = Pick<ForYouViewProps, 'onRoutePress' | 'onRouteStopsPress'> & { routes: RouteUsageSummary[] };

function MostUsedSection({ routes, onRoutePress, onRouteStopsPress }: MostUsedSectionProps) {
  const { colors } = useTheme();
  const { isPortrait, isLandscape } = useLayout();
  const bleedLeft = isLandscape ? LANDSCAPE_BLEED : SCREEN_MARGIN;
  const bleedRight = isLandscape ? 0 : SCREEN_MARGIN;
  // En horizontal la columna mide 345 como máximo: una tarjeta (200) cabe y dos (412) no.
  const hasFade = isLandscape && routes.length > 1;

  return (
    <View style={{ gap: SECTION_GAP }}>
      <SectionTitle label="Tus más usadas" />
      {/* Como en el Figma, las tarjetas se ven hasta el borde de la pantalla y no hasta el margen: el margen negativo
          agranda el área del carrusel y el relleno deja la primera tarjeta en su sitio. Arriba y abajo es igual, para
          no cortar la sombra. En horizontal se corta dentro de su columna. */}
      <View
        style={{
          marginLeft: -bleedLeft,
          marginRight: -bleedRight,
          marginTop: -SHADOW_TOP,
          marginBottom: -SHADOW_BOTTOM,
        }}
      >
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={{
            gap: CARDS_GAP,
            paddingLeft: bleedLeft,
            paddingRight: hasFade ? CAROUSEL_FADE_WIDTH : bleedRight,
            paddingTop: SHADOW_TOP,
            paddingBottom: SHADOW_BOTTOM,
          }}
        >
          {routes.map((route, index) => (
            <RouteCardCompact
              key={route.id}
              line={route.line}
              lineLabel={route.lineCode}
              title={route.name}
              subtitle={formatUsage(route.usage)}
              etaMinutes={route.nextBusMinutes}
              isFavorite={route.isFavorite}
              // Desviación: fuera de vertical hay poco alto y se quita el hueco de la fila superior (140 en vez de 230).
              compact={!isPortrait}
              onPress={() =>
                getForYouDestination({ section: 'mostUsed', index }) === 'stops'
                  ? onRouteStopsPress(route.id)
                  : onRoutePress(route.id)
              }
            />
          ))}
        </ScrollView>
        {hasFade ? (
          <LinearGradient
            pointerEvents="none"
            colors={[`${colors.bg.app}00`, colors.bg.app]}
            start={{ x: 0, y: 0 }}
            end={{ x: 1, y: 0 }}
            style={{ position: 'absolute', top: 0, bottom: 0, right: 0, width: CAROUSEL_FADE_WIDTH }}
          />
        ) : null}
      </View>
    </View>
  );
}

type RecommendedSectionProps = Pick<ForYouViewProps, 'onRoutePress'> & { route: RouteRecommendation };

function RecommendedSection({ route, onRoutePress }: RecommendedSectionProps) {
  return (
    <View style={{ gap: SECTION_GAP }}>
      <SectionTitle label="Recomendada para tu horario" icon="sparkles" />
      <TripCard
        line={route.line}
        lineLabel={route.lineCode}
        title={route.name}
        statusLabel={route.reasonText}
        statusTone="info"
        originStop={route.origin}
        destinationStop={route.destination}
        etaMinutes={route.etaMinutes}
        departureTime={route.departureTime}
        seatsTaken={route.seatsTotal - route.seatsFree}
        seatsTotal={route.seatsTotal}
        seatsLabel={formatFreeSeats(route)}
        busNumber={route.busNumber}
        onPress={() => onRoutePress(route.id)}
      />
    </View>
  );
}
