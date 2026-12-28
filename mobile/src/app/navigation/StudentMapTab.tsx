// Pestaña StudentMap: conecta la pantalla del módulo tracking con sus fuentes de datos y la BottomNav.
// Va en app/ porque un módulo no importa de app/ (RoleBottomNav) ni su presentation/ de infrastructure/.
import { SampleRiskZoneSource, StudentLiveMapScreen } from '@modules/tracking';

import { RoleBottomNav } from './RoleBottomNav';
import { studentLiveTripSource } from './studentLiveTripSource';

// Datos de ejemplo: aquí se cambian por la fuente real del backend.
const riskZoneSource = new SampleRiskZoneSource();

export function StudentMapTab() {
  return (
    <StudentLiveMapScreen source={studentLiveTripSource} riskZoneSource={riskZoneSource} bottomNav={<RoleBottomNav />} />
  );
}
