// Frases que lee el lector de pantalla en los organismos.
// Lógica pura: no importa el tema ni componentes, para poder probarla.
// Las partes vacías (o solo con espacios) se saltan, para que no queden ". ." ni ", ,".
import type { ChatAuthor } from './ChatBubble';
import { getReviewsText, hasRating, STAR_COUNT } from './driverRating';
import type { PermissionKind, PermissionState } from './PermissionIllustration';

/** El texto sin espacios a los lados; vacío si no hay texto. */
function clean(text: string | undefined): string {
  return text?.trim() ?? '';
}

/** `prefix` + texto, o vacío si el texto está vacío. */
function withPrefix(prefix: string, text: string | undefined): string {
  const value = clean(text);
  return value ? `${prefix}${value}` : '';
}

/** Une con `separator` solo las partes que tienen texto. */
function join(parts: (string | undefined)[], separator: string): string {
  return parts.map(clean).filter(Boolean).join(separator);
}

/** Une oraciones: salta las vacías y termina cada una en un punto, sin duplicarlo si ya lo trae. */
function sentences(...parts: (string | undefined)[]): string {
  return parts
    .map(clean)
    .filter(Boolean)
    .map((part) => (/[.!?…]$/.test(part) ? part : `${part}.`))
    .join(' ');
}

function minutesWord(minutes: number): string {
  return minutes === 1 ? 'minuto' : 'minutos';
}

// Un valor de gráfica que no es un número finito (NaN, Infinity) se lee "sin dato".
function chartValue(value: number): string {
  return Number.isFinite(value) ? String(value) : 'sin dato';
}

export function getTripCardLabel(p: {
  lineLabel: string;
  title: string;
  statusLabel: string;
  originStop: string;
  destinationStop: string;
  etaMinutes: number;
}): string {
  const origin = clean(p.originStop);
  const destination = clean(p.destinationStop);
  const route = origin && destination ? `De ${origin} a ${destination}` : origin ? `De ${origin}` : withPrefix('A ', destination);
  return sentences(
    join([withPrefix('Ruta ', p.lineLabel), p.title, p.statusLabel], ', '),
    join([route, `en ${p.etaMinutes} ${minutesWord(p.etaMinutes)}`], ', '),
  );
}

export function getDriverCardLabel(p: {
  name: string;
  rating: number;
  reviewCount: number;
  verified: boolean;
  detail: string;
}): string {
  return sentences(
    join(
      [
        p.name,
        hasRating(p.rating) ? `calificación ${p.rating} de ${STAR_COUNT}` : '',
        getReviewsText(p.reviewCount),
        p.verified ? 'conductor verificado' : '',
      ],
      ', ',
    ),
    ...p.detail.split('\n'),
  );
}

export function getBoardingToastLabel(
  p: { state: 'ok'; title: string; detail: string; boardedCount: number; capacity: number } | { state: 'error'; title: string; detail: string },
): string {
  return sentences(p.title, p.detail, p.state === 'ok' ? `${p.boardedCount} de ${p.capacity} a bordo` : '');
}

export function getNextStopBannerLabel(p: {
  stopName: string;
  distance: string;
  waitingCount: number;
  arrivalTime: string;
}): string {
  return sentences(
    `Siguiente parada${withPrefix(': ', p.stopName)}${withPrefix(', a ', p.distance)}`,
    join([`${p.waitingCount} esperando`, withPrefix('llegada ', p.arrivalTime)], ', '),
  );
}

export function getRouteCardCompactLabel(p: {
  lineLabel: string;
  title: string;
  subtitle: string;
  etaMinutes: number;
  isFavorite?: boolean;
}): string {
  return sentences(
    join([withPrefix('Ruta ', p.lineLabel), p.title, p.isFavorite ? 'favorita' : ''], ', '),
    p.subtitle,
    `Próximo en ${p.etaMinutes} ${minutesWord(p.etaMinutes)}`,
  );
}

export function getLiveBusHeroLabel(p: {
  busNumber: string;
  lineLabel: string;
  etaMinutes: number;
  stopName: string;
  detail: string;
  updatedLabel: string;
}): string {
  const stop = clean(p.stopName);
  return sentences(
    join(['En vivo', withPrefix('bus ', p.busNumber), withPrefix('ruta ', p.lineLabel)], ', '),
    `Llega a tu parada${stop ? `, ${stop},` : ''} en ${p.etaMinutes} ${minutesWord(p.etaMinutes)}`,
    p.detail,
    withPrefix('Actualizado ', p.updatedLabel),
  );
}

export function getCashCodeCardLabel(p: { code: string; title: string; hint: string }): string {
  return sentences(join([p.title, p.code], ': '), p.hint);
}

export function getPaymentSummaryLabel(p: {
  lineLabel: string;
  title: string;
  detail: string;
  zoneLabel: string;
  priceLabel: string;
}): string {
  return sentences(
    join([withPrefix('Ruta ', p.lineLabel), p.title], ', '),
    p.detail,
    join([p.zoneLabel, p.priceLabel], ', '),
  );
}

export function getDigitalCardLabel(p: {
  appName: string;
  name: string;
  career: string;
  idLabel: string;
  qrLabel: string;
}): string {
  return sentences(
    `Carnet digital${withPrefix(' de ', p.appName)}`,
    join([p.name, p.career, p.idLabel], ', '),
    p.qrLabel,
  );
}

// En offline la tarjeta muestra "—", que el lector pronuncia "raya": en la frase se dice "sin dato".
const SENSOR_NO_DATA = 'sin dato';

export function getSensorTileLabel(p: { label: string; value: string; offline: boolean; statusLabel: string }): string {
  return sentences(join([p.label, p.offline ? SENSOR_NO_DATA : p.value], ': '), withPrefix('Estado: ', p.statusLabel));
}

export function getChartCardLabel(p: {
  title: string;
  subtitle: string;
  deltaLabel?: string;
  data: { label: string; value: number }[];
}): string {
  const bars = join(
    p.data.map(({ label, value }) => join([label, chartValue(value)], ' ')),
    ', ',
  );
  return sentences(p.title, p.subtitle, p.deltaLabel, bars);
}

export function getPushNotificationLabel(p: { appName: string; timeLabel: string; title: string; body: string }): string {
  return sentences(join([p.appName, p.timeLabel], ', '), p.title, p.body);
}

export function getPlacesCarouselItemLabel(p: { name: string; detail: string }): string {
  return sentences(join([p.name, p.detail], ', '));
}

// Nombres de los permisos y de sus estados para el lector de pantalla.
const PERMISSION_NAMES: Record<PermissionKind, string> = {
  location: 'ubicación',
  camera: 'cámara',
  phone: 'teléfono',
  notifications: 'notificaciones',
};

const PERMISSION_STATE_TEXTS: Record<PermissionState, string> = {
  request: 'pendiente de solicitar',
  denied: 'denegado',
};

export function getPermissionIllustrationLabel(permission: PermissionKind, state: PermissionState): string {
  return sentences(`Permiso de ${PERMISSION_NAMES[permission]}: ${PERMISSION_STATE_TEXTS[state]}`);
}

/** "Kuntur dice: {mensaje}" o "Tú dices: {mensaje}". Sin mensaje, solo el prefijo: "Kuntur dice.". */
export function getChatBubbleLabel(p: { author: ChatAuthor; message: string; mascotName: string }): string {
  const prefix = p.author === 'bot' ? `${clean(p.mascotName)} dice` : 'Tú dices';
  return withPrefix(`${prefix}: `, p.message) || sentences(prefix);
}
