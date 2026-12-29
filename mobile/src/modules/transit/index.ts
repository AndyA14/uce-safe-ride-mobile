// API pública del módulo transit: lo demás se importa desde '@modules/transit'.
export type { NearbyStopSource } from './application/NearbyStopSource';
export type { RouteListSource } from './application/RouteListSource';
export type { NearbyStop } from './domain/nearbyStop';
export type * from './domain/routeSummary';
export { StudentRoutesScreen } from './presentation/StudentRoutesScreen';
export type { StudentRoutesScreenProps } from './presentation/StudentRoutesScreen';
// Datos de ejemplo: app/ los conecta a la pantalla hasta que exista el adaptador del backend.
export { SampleNearbyStopSource } from './infrastructure/SampleNearbyStopSource';
export { SampleRouteListSource } from './infrastructure/SampleRouteListSource';
