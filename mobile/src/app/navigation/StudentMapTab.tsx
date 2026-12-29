// Pestaña StudentMap: conecta la pantalla del módulo tracking con sus fuentes de datos y la BottomNav.
// Va en app/ porque un módulo no importa de app/ (RoleBottomNav) ni su presentation/ de infrastructure/.
import { useNavigation, type NavigationProp, type ParamListBase } from '@react-navigation/native';
import { useRef } from 'react';

import { StudentOfflineScreen } from '@modules/riders';
import { useConnectivity } from '@shared/connectivity/useConnectivity';
import { getConnectivityStatus } from '@shared/connectivity/connectivityStatus';
import { useToast } from '@shared/toast';
import { SampleRiskZoneSource, StudentLiveMapScreen } from '@modules/tracking';

import { RoleBottomNav } from './RoleBottomNav';
import { STUDENT_ROUTES_ROUTE } from './roleTabs';
import { studentLiveTripSource } from './studentLiveTripSource';

// Datos de ejemplo: aquí se cambian por la fuente real del backend.
const riskZoneSource = new SampleRiskZoneSource();

export function StudentMapTab() {
  const navigation = useNavigation<NavigationProp<ParamListBase>>();
  const { status, refresh } = useConnectivity();
  const toast = useToast();
  const retrying = useRef(false);

  async function retry() {
    if (retrying.current) return;
    retrying.current = true;
    try {
      const next = await refresh();
      if (getConnectivityStatus(next) !== 'online') {
        toast.show({ icon: 'wifi-off', message: 'Aún no pudimos confirmar la conexión.' });
      }
    } catch {
      toast.show({ icon: 'wifi-off', message: 'No pudimos comprobar la conexión.' });
    } finally {
      retrying.current = false;
    }
  }

  if (status === 'offline') {
    return <StudentOfflineScreen bottomNav={<RoleBottomNav />} onRetry={() => { void retry(); }} />;
  }

  return (
    <StudentLiveMapScreen
      source={studentLiveTripSource}
      riskZoneSource={riskZoneSource}
      // Desviación temporal: en el Figma abre Rutas · Para ti (pantalla 2); hasta que exista, Todas activas.
      onSearchPress={() => navigation.navigate(STUDENT_ROUTES_ROUTE)}
      bottomNav={<RoleBottomNav />}
    />
  );
}
