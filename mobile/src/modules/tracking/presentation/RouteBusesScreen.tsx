// Pantalla "Buses de la ruta" del Figma (Estudiante/Buses de la ruta): los buses de cada sentido, con su estado, su
// conductor y sus asientos. Recibe la fuente de datos y la navegación desde app/.
import { useState } from 'react';
import { Text, View } from 'react-native';

import { useTheme } from '@shared/theme';
import { Icon, IconButton } from '@shared/ui/atoms';
import { ListItem, SegmentedControl } from '@shared/ui/molecules';
import { ScreenState, TopBar } from '@shared/ui/organisms';
import { MessageTemplate, RowListTemplate } from '@shared/ui/templates';

import type { RouteBusesSource } from '../application/RouteBusesSource';
import { getBusDestination, getBusStatus, type BusDirection, type RouteBus } from '../domain/routeBuses';
import {
  BUSES_LEGEND,
  formatBusDescription,
  formatBusesTitle,
  formatBusName,
  getBusDirectionLabels,
  getBusLabel,
  NO_BUSES_TEXTS,
} from './routeBusesFormat';
import { getBusStatusBadge } from './tripStatusFormat';
import { useRouteBuses } from './useRouteBuses';

export type RouteBusesScreenProps = {
  source: RouteBusesSource;
  routeId: string;
  onBack: () => void;
  /** Abre Perfil del conductor de ese bus. */
  onDriverPress: (busNumber: string) => void;
  /** Abre Detalle de ruta. */
  onRouteDetailPress: () => void;
};

// Medidas del Figma, sin token.
const ROW_PADDING = 14;
const LEGEND_PADDING_HORIZONTAL = 14;
const LEGEND_GAP = 6;
const LEGEND_ICON_SIZE = 16;
// Título y selector van en una línea. En 360 de ancho sobran 10 y 5, así que no crecen con la letra del sistema.
const HEADER_MAX_FONT_SCALE = 1;
// "Ruta Norte · buses" mide 190 en Atkinson 22 Bold, más dos botones de 44 con 12 de separación y 16 de holgura.
const TOP_BAR_MIN_WIDTH = 190 + 2 * (44 + 12) + 16;

export function RouteBusesScreen({
  source,
  routeId,
  onBack,
  onDriverPress,
  onRouteDetailPress,
}: RouteBusesScreenProps) {
  const { colors } = useTheme();
  const routeBuses = useRouteBuses(source, routeId);
  const [direction, setDirection] = useState<BusDirection>('toCampus');

  // No está en el Figma: hasta el primer dato, solo el fondo, como en Detalle de ruta.
  if (routeBuses === undefined) return <View style={{ flex: 1, backgroundColor: colors.bg.app }} />;

  if (routeBuses === null) {
    return (
      <MessageTemplate
        topBar={<TopBar variant="back" title="Buses de la ruta" onBackPress={onBack} />}
        message={<ScreenState state="empty" {...NO_BUSES_TEXTS} />}
      />
    );
  }

  const labels = getBusDirectionLabels(routeBuses);
  const openBus = (bus: RouteBus) =>
    getBusDestination(bus) === 'driver' ? onDriverPress(bus.busNumber) : onRouteDetailPress();

  return (
    <RowListTemplate
      topBar={
        <TopBar
          variant="back"
          title={formatBusesTitle(routeBuses)}
          // La segunda línea es para pantallas de menos de 350: así el título no se corta.
          titleLines={2}
          titleMaxFontScale={HEADER_MAX_FONT_SCALE}
          onBackPress={onBack}
          // TODO: sin acción, porque el Figma no conecta esta estrella. Va sin relleno, como en este frame.
          action={<IconButton icon="star" accessibilityLabel="Ruta favorita" />}
        />
      }
      topBarMinWidth={TOP_BAR_MIN_WIDTH}
      selector={
        <SegmentedControl<BusDirection>
          options={[
            { value: 'toCampus', label: labels.toCampus },
            { value: 'fromCampus', label: labels.fromCampus },
          ]}
          value={direction}
          onChange={setDirection}
          maxFontSizeMultiplier={HEADER_MAX_FONT_SCALE}
        />
      }
      renderRows={(badgePlacement) =>
        routeBuses[direction].map((bus) => {
          const status = getBusStatus(bus);
          return (
            <ListItem
              key={bus.busNumber}
              // En el Figma, el bus que solo está programado lleva otro ícono.
              icon={bus.situation.kind === 'scheduled' ? 'bus' : 'bus-front'}
              title={formatBusName(bus)}
              description={formatBusDescription(bus)}
              badge={status && getBusStatusBadge(status)}
              badgePlacement={badgePlacement}
              showChevron
              paddingVertical={ROW_PADDING}
              onPress={() => openBus(bus)}
              accessibilityLabel={getBusLabel(bus, status)}
            />
          );
        })
      }
      renderLegend={(paddingVertical) => <Legend paddingVertical={paddingVertical} />}
    />
  );
}

function Legend({ paddingVertical }: { paddingVertical: number }) {
  const { colors, typography, radius } = useTheme();
  return (
    <View
      style={{
        flexDirection: 'row',
        alignItems: 'center',
        gap: LEGEND_GAP,
        paddingVertical,
        paddingHorizontal: LEGEND_PADDING_HORIZONTAL,
        borderRadius: radius.md,
        backgroundColor: colors.status.infoSoft,
      }}
    >
      <Icon name="shield-check" size={LEGEND_ICON_SIZE} color={colors.status.infoStrong} />
      <Text style={[typography.caption, { flex: 1, color: colors.status.infoStrong }]}>{BUSES_LEGEND}</Text>
    </View>
  );
}
