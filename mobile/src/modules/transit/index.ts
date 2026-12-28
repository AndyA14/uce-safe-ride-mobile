// API pública del módulo transit: lo demás se importa desde '@modules/transit'.
export type { NearbyStopSource } from './application/NearbyStopSource';
export type { NearbyStop } from './domain/nearbyStop';
// Datos de ejemplo: app/ los conecta a la pantalla hasta que exista el adaptador del backend.
export { SampleNearbyStopSource } from './infrastructure/SampleNearbyStopSource';
