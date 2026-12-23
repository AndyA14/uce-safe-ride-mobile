// Frases que lee el lector de pantalla en NextStopBanner, RouteCardCompact y LiveBusHero.
// Lógica pura: no importa el tema ni componentes, para poder probarla.

function minutesWord(minutes: number): string {
  return minutes === 1 ? 'minuto' : 'minutos';
}

export function getNextStopBannerLabel(p: {
  stopName: string;
  distance: string;
  waitingCount: number;
  arrivalTime: string;
}): string {
  return `Siguiente parada: ${p.stopName}, a ${p.distance}. ${p.waitingCount} esperando, llegada ${p.arrivalTime}.`;
}

export function getRouteCardCompactLabel(p: {
  lineLabel: string;
  title: string;
  subtitle: string;
  etaMinutes: number;
  isFavorite?: boolean;
}): string {
  const favorite = p.isFavorite ? ', favorita' : '';
  return `Ruta ${p.lineLabel}, ${p.title}${favorite}. ${p.subtitle}. Próximo en ${p.etaMinutes} ${minutesWord(p.etaMinutes)}.`;
}

export function getLiveBusHeroLabel(p: {
  busNumber: string;
  lineLabel: string;
  etaMinutes: number;
  stopName: string;
  detail: string;
  updatedLabel: string;
}): string {
  return (
    `En vivo, bus ${p.busNumber}, ruta ${p.lineLabel}. ` +
    `Llega a tu parada, ${p.stopName}, en ${p.etaMinutes} ${minutesWord(p.etaMinutes)}. ` +
    `${p.detail}. Actualizado ${p.updatedLabel}.`
  );
}

export function getCashCodeCardLabel(p: { code: string; title: string; hint: string }): string {
  return `${p.title}: ${p.code}. ${p.hint}.`;
}

export function getPaymentSummaryLabel(p: {
  lineLabel: string;
  title: string;
  detail: string;
  zoneLabel: string;
  priceLabel: string;
}): string {
  return `Ruta ${p.lineLabel}, ${p.title}. ${p.detail}. ${p.zoneLabel}, ${p.priceLabel}.`;
}

export function getDigitalCardLabel(p: {
  appName: string;
  name: string;
  career: string;
  idLabel: string;
  qrLabel: string;
}): string {
  return `Carnet digital de ${p.appName}. ${p.name}, ${p.career}, ${p.idLabel}. ${p.qrLabel}.`;
}

// En offline la tarjeta muestra "—", que el lector pronuncia "raya": en la frase se dice "sin dato".
const SENSOR_NO_DATA = 'sin dato';

export function getSensorTileLabel(p: { label: string; value: string; offline: boolean; statusLabel: string }): string {
  const value = p.offline ? SENSOR_NO_DATA : p.value;
  return `${p.label}: ${value}. Estado: ${p.statusLabel}.`;
}

export function getChartCardLabel(p: {
  title: string;
  subtitle: string;
  deltaLabel?: string;
  data: { label: string; value: number }[];
}): string {
  const delta = p.deltaLabel ? ` ${p.deltaLabel}.` : '';
  const bars = p.data.map(({ label, value }) => `${label} ${value}`).join(', ');
  return `${p.title}. ${p.subtitle}.${delta} ${bars}.`;
}
