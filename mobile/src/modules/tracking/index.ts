// API pública del módulo tracking: lo demás se importa desde '@modules/tracking'.
export { StudentLiveMapScreen } from './presentation/StudentLiveMapScreen';
export type { StudentLiveMapScreenProps } from './presentation/StudentLiveMapScreen';
export { RouteDetailScreen } from './presentation/RouteDetailScreen';
export type { RouteDetailScreenProps } from './presentation/RouteDetailScreen';
export { RouteStopsScreen } from './presentation/RouteStopsScreen';
export type { RouteStopsScreenProps } from './presentation/RouteStopsScreen';
export { DriverProfileScreen } from './presentation/DriverProfileScreen';
export type { DriverProfileScreenProps } from './presentation/DriverProfileScreen';
export { RouteBusesScreen } from './presentation/RouteBusesScreen';
export type { RouteBusesScreenProps } from './presentation/RouteBusesScreen';
// El viaje en vivo resumido, para la pantalla de inicio (módulo riders).
export { LiveTripHero } from './presentation/LiveTripHero';
export type { LiveTripHeroProps } from './presentation/LiveTripHero';
export type { LiveTripSource } from './application/LiveTripSource';
export type { RouteDetailSource } from './application/RouteDetailSource';
export type { RouteStopsSource } from './application/RouteStopsSource';
export type { DriverProfileSource } from './application/DriverProfileSource';
export type { RouteBusesSource } from './application/RouteBusesSource';
export type { RiskZoneSource } from './application/RiskZoneSource';
export type * from './domain/liveTrip';
export type * from './domain/riskZone';
export type { BusStatus, TripStatus } from './domain/tripStatus';
export type { RouteDetail } from './domain/routeDetail';
export type { DriverProfile, DriverReview } from './domain/driverProfile';
export type { RouteBus, RouteBuses } from './domain/routeBuses';
export type { RouteDirection, RouteStop, RouteStops } from './domain/routeStops';
// Datos de ejemplo: app/ los conecta a la pantalla hasta que exista el adaptador del backend.
export { SampleLiveTripSource } from './infrastructure/SampleLiveTripSource';
export { SampleRouteDetailSource } from './infrastructure/SampleRouteDetailSource';
export { SampleRouteStopsSource } from './infrastructure/SampleRouteStopsSource';
export { SampleDriverProfileSource } from './infrastructure/SampleDriverProfileSource';
export { SampleRouteBusesSource } from './infrastructure/SampleRouteBusesSource';
export { SampleRiskZoneSource } from './infrastructure/SampleRiskZoneSource';
