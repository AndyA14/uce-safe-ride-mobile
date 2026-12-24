// TEMPORAL (USR-87): pantalla de prueba de cada pestaña. Usa DashboardTemplate con la RoleBottomNav
// para comprobar que la barra queda como en el Figma, e incluye el selector de rol temporal.
// Se reemplaza por las pantallas reales de cada módulo.
import { useRoute } from '@react-navigation/native';
import { View } from 'react-native';

import { spacing } from '@shared/theme';
import { useToast } from '@shared/toast';
import { Button } from '@shared/ui/atoms';
import { AlertCard, SegmentedControl } from '@shared/ui/molecules';
import { TopBar } from '@shared/ui/organisms';
import { DashboardTemplate } from '@shared/ui/templates';

import { useSessionRole } from '../session/useSessionRole';
import { RoleBottomNav } from './RoleBottomNav';
import { getTabNumber, type SessionRole } from './roleTabs';

// TEMPORAL (USR-87): opciones del selector de rol de prueba.
const ROLE_OPTIONS: { value: SessionRole; label: string }[] = [
  { value: 'student', label: 'Estudiante' },
  { value: 'driver', label: 'Conductor' },
  { value: 'admin', label: 'Admin' },
];

export function TemporaryTabScreen() {
  const { role, setRole } = useSessionRole();
  const route = useRoute();
  const toast = useToast();
  const roleLabel = ROLE_OPTIONS.find((option) => option.value === role)?.label ?? role;

  return (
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
        </View>
      }
      mainCard={<SegmentedControl options={ROLE_OPTIONS} value={role} onChange={setRole} />}
      bottomNav={<RoleBottomNav />}
    />
  );
}
