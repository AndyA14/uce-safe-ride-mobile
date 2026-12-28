// Pestaña StudentMap: conecta la pantalla del módulo tracking con sus fuentes de datos y la BottomNav.
// Va en app/ porque un módulo no importa de app/ (RoleBottomNav) ni su presentation/ de infrastructure/.
import { SampleLiveTripSource, SampleRiskZoneSource, StudentLiveMapScreen } from '@modules/tracking';

import { RoleBottomNav } from './RoleBottomNav';

// Datos de ejemplo: aquí se cambian por las fuentes reales del backend.
const liveTripSource = new SampleLiveTripSource();
const riskZoneSource = new SampleRiskZoneSource();

export function StudentMapTab() {
  return (
    <StudentLiveMapScreen source={liveTripSource} riskZoneSource={riskZoneSource} bottomNav={<RoleBottomNav />} />
  );
}
