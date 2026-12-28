// API pública del módulo tracking: lo demás se importa desde '@modules/tracking'.
export { StudentLiveMapScreen } from './presentation/StudentLiveMapScreen';
export type { StudentLiveMapScreenProps } from './presentation/StudentLiveMapScreen';
// El viaje en vivo resumido, para la pantalla de inicio (módulo riders).
export { LiveTripHero } from './presentation/LiveTripHero';
export type { LiveTripHeroProps } from './presentation/LiveTripHero';
export type { LiveTripSource } from './application/LiveTripSource';
export type { RiskZoneSource } from './application/RiskZoneSource';
export type * from './domain/liveTrip';
export type * from './domain/riskZone';
// Datos de ejemplo: app/ los conecta a la pantalla hasta que exista el adaptador del backend.
export { SampleLiveTripSource } from './infrastructure/SampleLiveTripSource';
export { SampleRiskZoneSource } from './infrastructure/SampleRiskZoneSource';
