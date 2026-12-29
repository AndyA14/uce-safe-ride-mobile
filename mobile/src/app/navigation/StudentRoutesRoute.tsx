// Pantalla StudentRoutes: conecta la pantalla de Rutas del módulo transit con sus fuentes de datos y la BottomNav.
// Va en app/ por lo mismo que StudentMapTab. No es una pestaña: se abre encima de ellas desde el buscador del mapa.
import { SampleForYouRoutesSource, SampleRouteListSource, StudentRoutesScreen } from '@modules/transit';

import { RoleBottomNav } from './RoleBottomNav';

// Datos de ejemplo: aquí se cambian por las fuentes reales del backend.
const forYouSource = new SampleForYouRoutesSource();
const routeListSource = new SampleRouteListSource();

export function StudentRoutesRoute() {
  return (
    <StudentRoutesScreen forYouSource={forYouSource} routeListSource={routeListSource} bottomNav={<RoleBottomNav />} />
  );
}
