// API pública del módulo tracking: lo demás se importa desde '@modules/tracking'.
export { StudentLiveMapScreen } from './presentation/StudentLiveMapScreen';
export type { StudentLiveMapScreenProps } from './presentation/StudentLiveMapScreen';
export { RouteDetailScreen } from './presentation/RouteDetailScreen';
export type { RouteDetailScreenProps } from './presentation/RouteDetailScreen';
export { RouteStopsScreen } from './presentation/RouteStopsScreen';
export type { RouteStopsScreenProps } from './presentation/RouteStopsScreen';
// El viaje en vivo resumido, para la pantalla de inicio (módulo riders).
export { LiveTripHero } from './presentation/LiveTripHero';
export type { LiveTripHeroProps } from './presentation/LiveTripHero';
export type { LiveTripSource } from './application/LiveTripSource';
export type { RouteDetailSource } from './application/RouteDetailSource';
export type { RouteStopsSource } from './application/RouteStopsSource';
export type { RiskZoneSource } from './application/RiskZoneSource';
export type * from './domain/liveTrip';
export type * from './domain/riskZone';
export type { RouteDetail } from './domain/routeDetail';
export type { RouteDirection, RouteStop, RouteStops } from './domain/routeStops';
// Datos de ejemplo: app/ los conecta a la pantalla hasta que exista el adaptador del backend.
export { SampleLiveTripSource } from './infrastructure/SampleLiveTripSource';
export { SampleRouteDetailSource } from './infrastructure/SampleRouteDetailSource';
export { SampleRouteStopsSource } from './infrastructure/SampleRouteStopsSource';
export { SampleRiskZoneSource } from './infrastructure/SampleRiskZoneSource';
