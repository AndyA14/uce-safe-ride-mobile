// Pestaña StudentMap: conecta la pantalla del módulo tracking con su fuente de datos y la BottomNav.
// Va en app/ porque un módulo no importa de app/ (RoleBottomNav) ni su presentation/ de infrastructure/.
import { SampleLiveTripSource, StudentLiveMapScreen } from '@modules/tracking';

import { RoleBottomNav } from './RoleBottomNav';

// Datos de ejemplo: aquí se cambia por la fuente real del backend.
const liveTripSource = new SampleLiveTripSource();

export function StudentMapTab() {
  return <StudentLiveMapScreen source={liveTripSource} bottomNav={<RoleBottomNav />} />;
}
