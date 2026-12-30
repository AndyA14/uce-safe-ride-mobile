// Pantallas Estudiante/Mapa en vivo, Mapa · paradas y Mapa · zonas de riesgo del Figma (pestaña 2 del estudiante):
// el mismo mapa con el panel de llegada o el de paradas, y una capa de zonas que se enciende y se apaga.
// Recibe las fuentes de datos y la BottomNav desde app/.
import { useCallback, useRef, useState, type ReactNode } from 'react';
import { View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { IconButton } from '@shared/ui/atoms';
import { SearchBar } from '@shared/ui/molecules';
import { BusMarker, MapView, StopMarker, UserDot, type MapViewHandle } from '@shared/ui/organisms';
import { MapPanelTemplate, useMapPanelPadding } from '@shared/ui/templates';

import type { LiveTripSource } from '../application/LiveTripSource';
import type { RiskZoneSource } from '../application/RiskZoneSource';
import { routeCrossesHighRiskZone } from '../domain/riskZoneRoute';
import { insertBusInPath } from '../domain/routeGeometry';
import { ArrivalPanel } from './ArrivalPanel';
import { formatBusTitle, formatStopsTitle } from './liveTripFormat';
import { PanelHeader } from './PanelHeader';
import { RiskAlert } from './RiskAlert';
import { RiskLegend } from './RiskLegend';
import { HIDE_ZONES_LABEL, SHOW_ZONES_LABEL } from './riskZoneTexts';
import { StopsPanel } from './StopsPanel';
import { useLiveTrip } from './useLiveTrip';
import { useRiskZones } from './useRiskZones';

export type StudentLiveMapScreenProps = {
  source: LiveTripSource;
  riskZoneSource: RiskZoneSource;
  /** Al tocar el buscador: abre la lista de rutas, donde se escribe. */
  onSearchPress: () => void;
  /**
   * Al tocar la burbuja del buscador: abre Filtrar rutas. Desviación: en el Figma la burbuja del mapa no tiene destino
   * propio; se hace por coherencia con la de "Todas activas".
   */
  onFilterPress: () => void;
  bottomNav: ReactNode;
};

// Medidas del Figma. Las que coinciden con un token lo usan.
const CONTROLS_GAP = spacing.lg; // 16: entre el buscador y los botones
const BUTTONS_GAP = 10; // no hay token para 10
// El panel de paradas se abre en la altura máxima (584), la tercera de MapPanelTemplate.
const STOPS_SNAP_INDEX = 2;
const LEGEND_GAP = 13; // entre el buscador y la leyenda; no hay token para 13
// Altura media del panel con el aviso de zona alta: 352 + 97 del aviso + 16 de separación.
const ALERT_MID_HEIGHT = 465;

export function StudentLiveMapScreen({
  source,
  riskZoneSource,
  onSearchPress,
  onFilterPress,
  bottomNav,
}: StudentLiveMapScreenProps) {
  const { colors } = useTheme();
  const trip = useLiveTrip(source);
  const mapRef = useRef<MapViewHandle>(null);
  const riskZones = useRiskZones(riskZoneSource);
  // Desviación: el Figma no define cómo se enciende la capa de zonas. Lo hace el botón "layers", y empieza
  // apagada para que Mapa en vivo quede como en el Figma.
  const [isLayerOn, setIsLayerOn] = useState(false);
  const showZones = isLayerOn && riskZones !== undefined;
  const hasAlert = showZones && trip !== undefined && routeCrossesHighRiskZone(trip.route.path, riskZones);
  const midHeight = hasAlert ? ALERT_MID_HEIGHT : undefined;
  // Con el aviso, el panel tapa más mapa y la vista se vuelve a ajustar para que se vea toda la ruta.
  const mapPadding = useMapPanelPadding(midHeight);
  const [showStops, setShowStops] = useState(false);
  // Desviación: el Figma no define cómo volver al panel de llegada. Se vuelve al bajar el panel a la altura
  // mínima; en horizontal y 1:1, donde hay una sola altura, al arrastrar el grabber.
  const closeStops = useCallback(() => setShowStops(false), []);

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
          // Desviación: en el Figma las zonas son elipses; en el mapa son círculos, como en el backend.
          riskZones={showZones ? riskZones : undefined}
        >
          {trip.stops.filter(({ isOnMap }) => isOnMap).map((stop) => (
            <StopMarker key={stop.id} coordinate={stop.coordinate} type={stop.isMine ? 'mine' : 'default'} />
          ))}
          <UserDot coordinate={trip.userLocation} />
          <BusMarker coordinate={trip.bus.coordinate} heading={trip.bus.heading} />
        </MapView>
      }
      controls={
        // box-none: el mapa se puede mover también en el espacio libre junto a los botones.
        <View pointerEvents="box-none" style={{ gap: CONTROLS_GAP }}>
          <SearchBar
            placeholder="¿A dónde vas hoy?"
            onPress={onSearchPress}
            onFilterPress={onFilterPress}
            filterAccessibilityLabel="Filtrar rutas"
          />
          <View pointerEvents="box-none" style={{ flexDirection: 'row', alignItems: 'flex-start' }}>
            {showZones ? (
              // La leyenda va a 13 del buscador y los botones a 16: sube la diferencia. No recibe toques.
              <View pointerEvents="none" style={{ marginTop: LEGEND_GAP - CONTROLS_GAP }}>
                <RiskLegend />
              </View>
            ) : null}
            <View style={{ marginLeft: 'auto', gap: BUTTONS_GAP }}>
              {/* El Figma no define un aspecto de "encendido": lo indican la leyenda y las zonas. */}
              <IconButton
                icon="layers"
                accessibilityLabel={isLayerOn ? HIDE_ZONES_LABEL : SHOW_ZONES_LABEL}
                onPress={() => setIsLayerOn((isOn) => !isOn)}
              />
              <IconButton
                icon="locate-fixed"
                accessibilityLabel="Centrar en mi ubicación"
                onPress={() => mapRef.current?.centerOn(trip.userLocation)}
              />
            </View>
          </View>
        </View>
      }
      // Desviación del Figma: allí el aviso va encima del grabber; aquí, debajo, porque BottomSheet dibuja
      // el grabber arriba del todo. El aviso es solo del panel de llegada, no del de paradas.
      sheetBanner={<RiskAlert />}
      isBannerVisible={hasAlert && !showStops}
      midHeight={midHeight}
      sheetPeek={
        <PanelHeader route={trip.route} title={showStops ? formatStopsTitle(trip.stops.length) : formatBusTitle(trip)} />
      }
      sheet={
        showStops ? <StopsPanel trip={trip} /> : <ArrivalPanel trip={trip} onViewStops={() => setShowStops(true)} />
      }
      snapIndex={showStops ? STOPS_SNAP_INDEX : undefined}
      onCollapse={closeStops}
      bottomNav={bottomNav}
    />
  );
}
