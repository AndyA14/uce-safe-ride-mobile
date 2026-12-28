// Panel de llegada de Estudiante/Mapa en vivo: minutos hasta la parada, avance y botón de paradas.
// Va debajo de PanelHeader (la fila con la ruta y el bus).
// El relleno lateral de 24 y el inferior los pone el BottomSheet de MapPanelTemplate.
import { Text, View } from 'react-native';

import { spacing, useTheme } from '@shared/theme';
import { Button, Progress } from '@shared/ui/atoms';

import type { LiveTrip } from '../domain/liveTrip';
import { formatArrivalDetail } from './liveTripFormat';
import { useNow } from './useLiveTrip';

// Medidas del Figma. Las que coinciden con un token lo usan.
const PANEL_GAP = spacing.lg; // 16
const ETA_ROW_HEIGHT = 44;
const ETA_ROW_GAP = spacing.md; // 12
// Las medidas recibidas no dan estas separaciones: se usan las de LiveBusHero.
const ETA_UNIT_GAP = 3;
const TEXTS_GAP = spacing['2xs']; // 2

export type ArrivalPanelProps = {
  trip: LiveTrip;
  onViewStops: () => void;
};

export function ArrivalPanel({ trip, onViewStops }: ArrivalPanelProps) {
  const { colors, typography } = useTheme();
  const now = useNow();
  const { arrival } = trip;

  return (
    // paddingTop: la misma separación de 16 con la fila de PanelHeader.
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

      <Button label="Ver paradas de la ruta" icon="map-pin" onPress={onViewStops} />
    </View>
  );
}
