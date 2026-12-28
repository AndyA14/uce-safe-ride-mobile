// Panel de paradas de Estudiante/Mapa · paradas: el recorrido, parada por parada. Va debajo de PanelHeader.
// El relleno lateral de 24 y el inferior los pone el BottomSheet de MapPanelTemplate.
// Desviación del Figma: arriba hay 10 hasta el grabber, como en el Figma, pero la fila superior empieza a 28
// por la zona táctil del grabber (BottomSheet), igual que en el panel de llegada.
import { View } from 'react-native';

import { StopTimelineItem } from '@shared/ui/molecules';

import type { LiveTrip } from '../domain/liveTrip';
import { formatStopDetail } from './liveTripFormat';

// Medida del Figma: entre la fila superior y las paradas, y entre ellas. No hay token para 6.
const PANEL_GAP = 6;

export function StopsPanel({ trip }: { trip: LiveTrip }) {
  return (
    <View style={{ gap: PANEL_GAP, paddingTop: PANEL_GAP }}>
      {trip.stops.map((stop) => (
        <StopTimelineItem
          key={stop.id}
          state={stop.state}
          name={stop.name}
          detail={formatStopDetail(stop, trip.arrival.etaMinutes)}
          time={stop.time}
        />
      ))}
    </View>
  );
}
