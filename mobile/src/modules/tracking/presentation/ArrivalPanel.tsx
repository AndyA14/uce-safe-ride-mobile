// Panel de llegada de Estudiante/Mapa en vivo: bus y ruta, minutos hasta la parada, avance y botón de paradas.
// Va en dos partes: ArrivalPanelHeader se ve en las 3 alturas del panel y ArrivalPanel, desde que sube de la mínima.
// El relleno lateral de 24 y el inferior los pone el BottomSheet de MapPanelTemplate.
import { Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Badge, Button, Progress, RouteBadge } from '@shared/ui/atoms';

import type { LiveTrip } from '../domain/liveTrip';
import { formatArrivalDetail, formatBusTitle } from './liveTripFormat';
import { useNow } from './useLiveTrip';

// Medidas del Figma. Las que coinciden con un token lo usan.
const PANEL_GAP = spacing.lg; // 16
const ETA_ROW_HEIGHT = 44;
const ETA_ROW_GAP = spacing.md; // 12
// Las medidas recibidas no dan estas separaciones: se usan las de TripCard y LiveBusHero.
const HEADER_GAP = spacing.sm; // 8
const ETA_UNIT_GAP = 3;
const TEXTS_GAP = spacing['2xs']; // 2

/** Fila de la ruta y el bus. */
export function ArrivalPanelHeader({ trip }: { trip: LiveTrip }) {
  const { colors, typography } = useTheme();

  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: HEADER_GAP }}>
      <RouteBadge line={trip.route.line} label={trip.route.label} />
      <Text numberOfLines={1} style={[typography.titleMedium, { flex: 1, color: colors.text.primary }]}>
        {formatBusTitle(trip)}
      </Text>
      <Badge label="En vivo" tone="success" />
    </View>
  );
}

/** Minutos hasta la parada, avance y botón. Va debajo de ArrivalPanelHeader. */
export function ArrivalPanel({ trip }: { trip: LiveTrip }) {
  const { colors, typography } = useTheme();
  const now = useNow();
  const { arrival } = trip;

  return (
    // paddingTop: la misma separación de 16 con la fila de ArrivalPanelHeader.
    <View style={{ gap: PANEL_GAP, paddingTop: PANEL_GAP }}>
      {/* Alto mínimo y no fijo: en pantallas angostas el detalle pasa a dos líneas. */}
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: ETA_ROW_GAP, minHeight: ETA_ROW_HEIGHT }}>
        <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: ETA_UNIT_GAP }}>
          <Text style={[typography.numericEta, { color: colors.brand.primary }]}>{arrival.etaMinutes}</Text>
          <Text style={[typography.labelMedium, { color: colors.text.muted }]}>min</Text>
        </View>
        <View style={{ flex: 1, gap: TEXTS_GAP }}>
          <Text style={[typography.titleMedium, { color: colors.text.primary }]}>Llega a {arrival.stopName}</Text>
          <Text style={[typography.caption, { color: colors.text.muted }]}>
            {formatArrivalDetail(arrival, trip.updatedAt, now)}
          </Text>
        </View>
      </View>

      <Progress value={arrival.progress} />

      {/* Sin acción todavía: la conecta el siguiente paso de USR-88. */}
      <Button label="Ver paradas de la ruta" icon="map-pin" />
    </View>
  );
}
