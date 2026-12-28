// Pantalla Estudiante/Inicio del Figma (pestaña 1 del estudiante): saludo, bus en vivo, paradas cercanas y accesos.
// Recibe las fuentes de datos, la navegación y la BottomNav desde app/.
//
// Desviación: en vertical el saludo queda fijo arriba y se desplaza el resto; en horizontal y 1:1, que el Figma
// no define, se desplaza con el contenido. Así reparte DashboardTemplate.
import type { ReactNode } from 'react';
import { View } from 'react-native';

import { LiveTripHero, type LiveTripSource } from '@modules/tracking';
import type { NearbyStopSource } from '@modules/transit';
import { useTheme } from '@shared/theme';
import type { IconName } from '@shared/ui/atoms';
import { ListItem } from '@shared/ui/molecules';
import { PlacesCarousel } from '@shared/ui/organisms';
import { DashboardTemplate } from '@shared/ui/templates';

import type { StudentHomeSource } from '../application/StudentHomeSource';
import type { HomeShortcut } from '../domain/studentHome';
import { HomeHeader } from './HomeHeader';
import { formatDeparture, formatStopDetail } from './studentHomeFormat';
import { useNearbyStops, useStudentHome } from './useStudentHome';

export type StudentHomeScreenProps = {
  homeSource: StudentHomeSource;
  liveTripSource: LiveTripSource;
  nearbyStopSource: NearbyStopSource;
  /** Abre la pestaña Mapa. */
  onOpenMap: () => void;
  bottomNav: ReactNode;
};

// Medida del Figma. La separación entre bloques la pone DashboardTemplate.
const SHORTCUTS_GAP = 10; // no hay token para 10

// Aspecto de cada acceso en el Figma: solo el asistente lleva flecha.
const SHORTCUT_LOOK: Record<HomeShortcut['id'], { icon: IconName; showChevron: boolean }> = {
  'route-assistant': { icon: 'sparkles', showChevron: true },
  'driver-schedules': { icon: 'calendar', showChevron: false },
};

export function StudentHomeScreen({
  homeSource,
  liveTripSource,
  nearbyStopSource,
  onOpenMap,
  bottomNav,
}: StudentHomeScreenProps) {
  const { colors } = useTheme();
  const home = useStudentHome(homeSource);
  const nearbyStops = useNearbyStops(nearbyStopSource);

  // No está en el Figma: hasta tener los datos, solo el fondo. Con datos de ejemplo es un instante;
  // con los reales harán falta los estados de carga y de error.
  if (!home || !nearbyStops) return <View style={{ flex: 1, backgroundColor: colors.bg.app }} />;

  return (
    <DashboardTemplate
      topBar={<HomeHeader firstName={home.firstName} hasNewNotifications={home.hasNewNotifications} />}
      // Desviación: el Figma no define qué pasa al tocar la tarjeta. Abre la pestaña Mapa.
      hero={<LiveTripHero source={liveTripSource} detail={formatDeparture(home.departure)} onPress={onOpenMap} />}
      mainCard={[
        <PlacesCarousel
          key="places"
          items={nearbyStops.map((stop) => ({
            id: stop.id,
            name: stop.name,
            detail: formatStopDetail(stop, home.destinationStopId),
          }))}
          onActionPress={onOpenMap}
        />,
        // Sin acción por ahora: el asistente es de USR-91 y los horarios, de USR-89.
        <View key="shortcuts" style={{ gap: SHORTCUTS_GAP }}>
          {home.shortcuts.map(({ id, title, description }) => (
            <ListItem key={id} title={title} description={description} {...SHORTCUT_LOOK[id]} />
          ))}
        </View>,
      ]}
      bottomNav={bottomNav}
    />
  );
}
