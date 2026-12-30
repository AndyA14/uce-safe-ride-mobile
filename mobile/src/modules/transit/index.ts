// API pública del módulo transit: lo demás se importa desde '@modules/transit'.
export type { ForYouRoutesSource } from './application/ForYouRoutesSource';
export type { NearbyStopSource } from './application/NearbyStopSource';
export type { RouteListSource } from './application/RouteListSource';
export type * from './domain/forYouRoutes';
export type { RouteFilters } from './domain/routeFilters';
export type { NearbyStop } from './domain/nearbyStop';
export type * from './domain/routeSummary';
export { RouteFiltersScreen } from './presentation/RouteFiltersScreen';
export type { RouteFiltersScreenProps } from './presentation/RouteFiltersScreen';
export { StudentRoutesScreen } from './presentation/StudentRoutesScreen';
export type { StudentRoutesScreenProps } from './presentation/StudentRoutesScreen';
// Datos de ejemplo: app/ los conecta a la pantalla hasta que exista el adaptador del backend.
export { SampleForYouRoutesSource } from './infrastructure/SampleForYouRoutesSource';
export { SampleNearbyStopSource } from './infrastructure/SampleNearbyStopSource';
export { SampleRouteListSource } from './infrastructure/SampleRouteListSource';
export { SAMPLE_ROUTE_FILTERS } from './infrastructure/sampleRouteFilters';
export { SAMPLE_STUDENT_FACULTY } from './infrastructure/sampleStudentFaculty';
