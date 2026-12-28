// TEMPORAL (USR-88): mapa a pantalla completa para probar MapView y sus marcadores.
// Se borra junto con TemporaryTabScreen, cuando existan las pantallas reales.
import { Modal, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { spacing } from '@shared/theme';
import { IconButton } from '@shared/ui/atoms';
import { BusMarker, MapView, StopMarker, UserDot, type MapRiskZone } from '@shared/ui/organisms';

// Datos de ejemplo: coordenadas de backend/scripts/seed_demo.py.
const CARCELEN = { latitude: -0.0943, longitude: -78.4729 };
const LA_OFELIA = { latitude: -0.1121, longitude: -78.4929 };
const LA_Y = { latitude: -0.1753, longitude: -78.4858 };
const UCE = { latitude: -0.2003, longitude: -78.5034 };
const EL_EJIDO = { latitude: -0.2085, longitude: -78.4975 };
// Ejemplo: punto medio entre La Ofelia y La Y, para que el bus no tape una parada.
const BUS = { latitude: -0.1437, longitude: -78.48935 };
// Rumbo aproximado de La Ofelia a La Y.
const BUS_HEADING = 174;

// La ruta une las paradas en línea recta: no sigue las calles.
const ROUTE = { coordinates: [CARCELEN, LA_OFELIA, BUS, LA_Y, UCE], doneCount: 3 };
const VIEW_COORDINATES = [...ROUTE.coordinates, EL_EJIDO];

// Zonas inventadas para la prueba: ni el lugar, ni el radio, ni el nivel son datos reales.
const RISK_ZONES: MapRiskZone[] = [
  { id: 'high', center: LA_OFELIA, radiusMeters: 900, level: 'HIGH' },
  { id: 'medium', center: LA_Y, radiusMeters: 700, level: 'MEDIUM' },
  { id: 'low', center: UCE, radiusMeters: 500, level: 'LOW' },
];

export function TemporaryMapModal({ visible, onClose }: { visible: boolean; onClose: () => void }) {
  const insets = useSafeAreaInsets();

  return (
    <Modal
      visible={visible}
      animationType="slide"
      statusBarTranslucent
      navigationBarTranslucent
      supportedOrientations={['portrait', 'landscape']}
      onRequestClose={onClose}
    >
      <View style={{ flex: 1 }}>
        <MapView coordinates={VIEW_COORDINATES} route={ROUTE} riskZones={RISK_ZONES}>
          <StopMarker coordinate={CARCELEN} />
          <StopMarker coordinate={LA_OFELIA} />
          <StopMarker coordinate={LA_Y} type="mine" />
          <StopMarker coordinate={UCE} />
          <UserDot coordinate={EL_EJIDO} />
          <BusMarker coordinate={BUS} heading={BUS_HEADING} />
        </MapView>
        <View style={{ position: 'absolute', top: insets.top + spacing.lg, left: insets.left + spacing.xl }}>
          <IconButton icon="x" accessibilityLabel="Cerrar mapa" onPress={onClose} />
        </View>
      </View>
    </Modal>
  );
}
