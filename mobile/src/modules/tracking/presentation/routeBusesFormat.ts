// Textos de Buses de la ruta. Lógica pura, sin React Native ni el tema, para poder probarla.
import { getFreeSeats, type BusDirection, type BusStatus, type RouteBus, type RouteBuses } from '../domain/routeBuses';

/** "Ruta Norte · buses" */
export function formatBusesTitle({ routeName }: Pick<RouteBuses, 'routeName'>): string {
  return `${routeName} · buses`;
}

/** "Ida · hacia la UCE" y "Vuelta · desde la UCE" */
export function getBusDirectionLabels({ campusName }: Pick<RouteBuses, 'campusName'>): Record<BusDirection, string> {
  return { toCampus: `Ida · hacia la ${campusName}`, fromCampus: `Vuelta · desde la ${campusName}` };
}

/** "Bus 12 · Carlos Patiño" o, si solo está programado, "Bus 15 · sale 07:10" */
export function formatBusName({ busNumber, driverName, situation }: RouteBus): string {
  return `Bus ${busNumber} · ${situation.kind === 'scheduled' ? `sale ${situation.departureTime}` : driverName}`;
}

/** La segunda línea de cada bus, con los textos del Figma. */
export function formatBusDescription(bus: RouteBus): string {
  const { situation, driverName } = bus;
  const seats = `${bus.seatsTaken}/${bus.seatsTotal}`;
  switch (situation.kind) {
    case 'onRoute':
      return `Llega a tu parada en ${situation.etaMinutes} min · ${seats} asientos`;
    case 'departing': {
      const { from, departure } = situation;
      // En el Figma, la salida en minutos va sin la palabra "asientos".
      return 'inMinutes' in departure
        ? `Sale de ${from} en ${departure.inMinutes} min · ${seats}`
        : `Sale de ${from} ${departure.time} · ${seats} asientos`;
    }
    case 'parked':
      return `En ${situation.place} · ${seats} asientos`;
    case 'scheduled': {
      const free = getFreeSeats(bus);
      return `${free} ${free === 1 ? 'asiento libre' : 'asientos libres'} · Conduce ${driverName}`;
    }
  }
}

/** Insignia de cada estado. Los tonos son los del átomo Badge. */
export const BUS_STATUS_BADGES = {
  onRoute: { label: 'En ruta', tone: 'success' },
  departing: { label: 'Por salir', tone: 'info' },
  full: { label: 'Lleno', tone: 'warning' },
} as const satisfies Record<BusStatus, { label: string; tone: string }>;

/** Para el lector de pantalla: título, estado y descripción. */
export function getBusLabel(bus: RouteBus, status: BusStatus | undefined): string {
  return [formatBusName(bus), status && BUS_STATUS_BADGES[status].label, formatBusDescription(bus)]
    .filter(Boolean)
    .join(', ');
}

export const BUSES_LEGEND = 'Toca un bus para ver quién conduce, su calificación y ocupación.';

// Desviación: el Figma no define una ruta sin buses. Textos propios.
export const NO_BUSES_TEXTS = {
  title: 'Buses no disponibles',
  message: 'Todavía no tenemos los buses de esta ruta.',
};
