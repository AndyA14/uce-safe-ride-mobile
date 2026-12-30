// Textos de Perfil del conductor. Lógica pura, sin React Native ni el tema, para poder probarla.
// "4.9 · 128 reseñas" y las estrellas los arma DriverCard (driverRating.ts).
import type { DriverProfile, DriverReview } from '../domain/driverProfile';
import type { RouteDetail } from '../domain/routeDetail';

const count = (value: number, singular: string, plural: string) => `${value} ${value === 1 ? singular : plural}`;

/** Dos líneas: "Licencia tipo D · 6 años en la UCE" y "312 viajes · 98% puntual · 0 incidentes" */
export function formatDriverDetail(
  profile: Pick<DriverProfile, 'licenseType' | 'yearsAtUce' | 'tripCount' | 'onTimePercent' | 'incidentCount'>,
): string {
  const { licenseType, yearsAtUce, tripCount, onTimePercent, incidentCount } = profile;
  return [
    `Licencia tipo ${licenseType} · ${count(yearsAtUce, 'año', 'años')} en la UCE`,
    `${count(tripCount, 'viaje', 'viajes')} · ${onTimePercent}% puntual · ${count(incidentCount, 'incidente', 'incidentes')}`,
  ].join('\n');
}

/** "“Siempre espera en la parada” · Valeria, ayer" */
export function formatReview({ comment, authorName, dateLabel }: DriverReview): string {
  return `“${comment}” · ${authorName}, ${dateLabel}`;
}

/** "12 · PBX-1234": TripCard le pone "Bus" delante. */
export function formatBusWithPlate({ trip, busPlate }: Pick<RouteDetail, 'trip' | 'busPlate'>): string {
  return `${trip.busNumber} · ${busPlate}`;
}

/** "18/30", sin la palabra "asientos", como en este frame del Figma. */
export function formatSeats({ seatsTaken, seatsTotal }: Pick<RouteDetail, 'seatsTaken' | 'seatsTotal'>): string {
  return `${seatsTaken}/${seatsTotal}`;
}

export const PRIVACY_NOTE = 'Por privacidad no mostramos teléfono ni datos personales del conductor.';

// Desviación: el Figma no define una ruta sin conductor asignado. Textos propios.
export const NO_PROFILE_TEXTS = {
  title: 'Perfil no disponible',
  message: 'Todavía no tenemos los datos del conductor de esta ruta.',
};
