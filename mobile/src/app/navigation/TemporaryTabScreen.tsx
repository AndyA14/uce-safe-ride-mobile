// TEMPORAL (USR-87): pantalla de prueba de cada pestaña. Usa DashboardTemplate con la RoleBottomNav
// para comprobar que la barra queda como en el Figma, e incluye el selector de rol temporal.
// Se reemplaza por las pantallas reales de cada módulo.
import { useNavigation, useRoute, type NavigationProp, type ParamListBase } from '@react-navigation/native';
import { useState } from 'react';
import { View } from 'react-native';

import { spacing } from '@shared/theme';
import { useToast } from '@shared/toast';
import { Button } from '@shared/ui/atoms';
import { AlertCard, SegmentedControl } from '@shared/ui/molecules';
import { RouteMenuOverlay, TopBar, TripCard } from '@shared/ui/organisms';
import { DashboardTemplate } from '@shared/ui/templates';

import { useSessionRole } from '../session/useSessionRole';
import { RoleBottomNav } from './RoleBottomNav';
import { getTabNumber, type SessionRole } from './roleTabs';
import { TemporaryMapModal } from './TemporaryMapModal';
import { STUDENT_PERMISSION_ROUTE } from './StudentPermissionFlow';

// TEMPORAL (USR-87): opciones del selector de rol de prueba.
const ROLE_OPTIONS: { value: SessionRole; label: string }[] = [
  { value: 'student', label: 'Estudiante' },
  { value: 'driver', label: 'Conductor' },
  { value: 'admin', label: 'Admin' },
];

export function TemporaryTabScreen() {
  const { role, setRole } = useSessionRole();
  const route = useRoute();
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const toast = useToast();
  const [routeMenuVisible, setRouteMenuVisible] = useState(false);
  const [mapVisible, setMapVisible] = useState(false);
  const roleLabel = ROLE_OPTIONS.find((option) => option.value === role)?.label ?? role;

  // TEMPORAL (USR-87): cada acción del menú de prueba lo cierra y muestra un aviso.
  const closeMenuWith = (message: string) => () => {
    setRouteMenuVisible(false);
    toast.show({ icon: 'check', message });
  };

  return (
    <>
      <DashboardTemplate
        topBar={<TopBar variant="greeting" greeting="TEMPORAL (USR-87)" name={roleLabel} />}
        hero={
          <AlertCard
            tone="info"
            title={`Pestaña ${getTabNumber(role, route.name)} de 4`}
            description="Pantalla temporal para comprobar la navegación por rol y la BottomNav."
          />
        }
        // TEMPORAL (USR-87): botones para probar los avisos. Textos de ejemplo.
        notice={
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: spacing.sm }}>
            <Button
              label="Probar aviso"
              size="md"
              variant="secondary"
              onPress={() => toast.show({ icon: 'locate-fixed', message: 'Ubicación activada' })}
            />
            <Button
              label="Probar deshacer"
              size="md"
              variant="secondary"
              onPress={() =>
                toast.showUndo({
                  title: 'Reserva cancelada',
                  description: 'Ruta Norte · 06:30',
                  onUndo: () => toast.show({ icon: 'check', message: 'Reserva recuperada' }),
                })
              }
            />
            <Button label="Probar menú de ruta" size="md" variant="secondary" onPress={() => setRouteMenuVisible(true)} />
            {/* TEMPORAL (USR-88): abre el mapa de prueba. */}
            <Button label="Probar mapa" size="md" variant="secondary" onPress={() => setMapVisible(true)} />
            {__DEV__ && role === 'student' && route.name === 'StudentProfile' && (
              <>
                <Button label="Probar permisos" size="md" variant="secondary"
                  onPress={() => navigation.navigate(STUDENT_PERMISSION_ROUTE)} />
                <Button label="Panel de permisos" size="md" variant="secondary"
                  onPress={() => navigation.navigate(STUDENT_PERMISSION_ROUTE, { initialPanel: true })} />
              </>
            )}
          </View>
        }
        mainCard={<SegmentedControl options={ROLE_OPTIONS} value={role} onChange={setRole} />}
        bottomNav={<RoleBottomNav />}
      />
      {/* TEMPORAL (USR-87): menú de ruta con una TripCard de ejemplo (la del Figma: Ruta Norte, línea N). */}
      <RouteMenuOverlay
        visible={routeMenuVisible}
        onClose={() => setRouteMenuVisible(false)}
        tripCard={
          <TripCard
            line="N"
            lineLabel="N1"
            title="Ruta Norte"
            statusLabel="A tiempo"
            statusTone="success"
            originStop="La Prensa"
            destinationStop="UCE Ciudadela"
            etaMinutes={6}
            departureTime="06:30"
            seatsTaken={28}
            seatsTotal={40}
            busNumber="Bus 12"
          />
        }
        onFavorite={closeMenuWith('Marcada como favorita')}
        onReminder={closeMenuWith('Recordatorio creado')}
        onViewStops={closeMenuWith('Paradas de la ruta')}
        onShare={closeMenuWith('Ruta compartida')}
      />
      {/* TEMPORAL (USR-88): mapa a pantalla completa con datos de ejemplo. */}
      <TemporaryMapModal visible={mapVisible} onClose={() => setMapVisible(false)} />
    </>
  );
}
