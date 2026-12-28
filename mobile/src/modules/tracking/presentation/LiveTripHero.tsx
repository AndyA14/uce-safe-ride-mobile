// El viaje en vivo resumido: LiveBusHero con la ruta y el bus sobre el mapa. Lo usa la pantalla de inicio.
// Escucha la fuente aquí, para que solo esta tarjeta se vuelva a dibujar cada segundo.
import { spacing } from '@shared/theme';
import { BusMarker, LiveBusHero, MapView } from '@shared/ui/organisms';

import type { LiveTripSource } from '../application/LiveTripSource';
import { insertBusInPath } from '../domain/routeGeometry';
import { formatSecondsAgo } from './liveTripFormat';
import { useLiveTrip, useNow } from './useLiveTrip';

export type LiveTripHeroProps = {
  source: LiveTripSource;
  /** Segunda línea del panel, por ejemplo "Sal de casa a las 06:20 · caminas 4 min". */
  detail: string;
  onPress?: () => void;
};

// Lo que tapa LiveBusHero (232 de alto) sobre el mapa: abajo, el panel (94 con el detalle en 2 líneas) y su
// separación de 12. Arriba solo la separación: la píldora y el RouteBadge van en las esquinas, y la ruta de
// ejemplo, de norte a sur, pasa entre los dos.
const MAP_PADDING = { top: spacing.md, bottom: 94 + spacing.md };
// El tamaño menor de BusMarker en el Figma (el de la flota): con 72 taparía casi toda la ruta en esta tarjeta.
const BUS_SIZE = 56;

export function LiveTripHero({ source, detail, onPress }: LiveTripHeroProps) {
  const trip = useLiveTrip(source);
  const now = useNow();

  // El Figma no define la tarjeta sin un viaje en vivo. Con datos de ejemplo no llega a verse.
  if (!trip) return null;

  return (
    <LiveBusHero
      busNumber={trip.busNumber}
      line={trip.route.line}
      lineLabel={trip.route.label}
      etaMinutes={trip.arrival.etaMinutes}
      stopName={trip.arrival.stopName}
      detail={detail}
      updatedLabel={formatSecondsAgo(trip.updatedAt, now)}
      onPress={onPress}
    >
      {/* Desviación: en el Figma el fondo es una imagen de un mapa; aquí es el mapa real, sin moverse al tocarlo.
          El logo de Google queda debajo del panel de llegada. */}
      <MapView
        interactive={false}
        coordinates={trip.route.path}
        viewPadding={MAP_PADDING}
        route={insertBusInPath(trip.route.path, trip.bus.coordinate)}
      >
        <BusMarker coordinate={trip.bus.coordinate} heading={trip.bus.heading} size={BUS_SIZE} />
      </MapView>
    </LiveBusHero>
  );
}
