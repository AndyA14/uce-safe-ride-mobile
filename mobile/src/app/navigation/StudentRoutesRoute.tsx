// Pantalla StudentRoutes: conecta la lista de rutas del módulo transit con su fuente de datos y la BottomNav.
// Va en app/ por lo mismo que StudentMapTab. No es una pestaña: se abre encima de ellas desde el buscador del mapa.
import { SampleRouteListSource, StudentRoutesScreen } from '@modules/transit';

import { RoleBottomNav } from './RoleBottomNav';

// Datos de ejemplo: aquí se cambian por la fuente real del backend.
const routeListSource = new SampleRouteListSource();

export function StudentRoutesRoute() {
  return <StudentRoutesScreen source={routeListSource} bottomNav={<RoleBottomNav />} />;
}
