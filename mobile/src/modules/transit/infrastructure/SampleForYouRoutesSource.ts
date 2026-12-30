// Fuente de ejemplo de "Para ti", sin red. Textos y cifras del Figma (Estudiante/Rutas · Para ti), salvo los códigos
// S1 y V1: el Figma pone "N1" en las tres rutas, por error de copia. S1 es el de "Todas activas"; V1 es INVENTADO.
//
// Se cambia por un adaptador que una, por route_id:
// - GET /riders/me/usage (UsageOut: route_id, trips, last_used_at): trips es el total, así que el período es "all-time".
// - GET /riders/me/for-you (ForYouOut: route_name, departure, available_seats, reason, reason_text, stop_id).
// - GET /routes: nombre, origen y destino. GET /riders/me/favourites: si es favorita.
// - GET /trips/upcoming, por trip_id: la capacidad, que ForYouOut no trae.
// Lo que el backend todavía no entrega:
// - La línea que da el color y su código.
// - El número del bus.
// - Los minutos para el próximo bus de una ruta: el ETA es por viaje y parada.
// - El conteo "este mes".
// - El ahorro "8 Min menos" y la recomendación por horario: reason es FAVOURITE, FREQUENT o NEARBY, y reason_text
//   ("Viajas seguido en esta ruta (14 viajes)") es muy largo para la insignia.
import type { ForYouRoutesSource } from '../application/ForYouRoutesSource';
import type { ForYouRoutes } from '../domain/forYouRoutes';

export const SAMPLE_FOR_YOU_ROUTES: ForYouRoutes = {
  mostUsed: [
    {
      id: 'sample-ruta-norte',
      line: 'N',
      lineCode: 'N1',
      name: 'Ruta Norte',
      isFavorite: true,
      usage: { trips: 14, period: 'month' },
      nextBusMinutes: 6,
    },
    {
      id: 'sample-ruta-sur',
      line: 'S',
      lineCode: 'S1',
      name: 'Ruta Sur',
      isFavorite: true,
      // El Figma no dice "este mes" en esta tarjeta.
      usage: { trips: 5, period: 'all-time' },
      nextBusMinutes: 14,
    },
  ],
  recommended: {
    id: 'sample-ruta-valles',
    line: 'V',
    lineCode: 'V1',
    name: 'Ruta Valles',
    origin: 'Cumbayá',
    destination: 'UCE · Ciudadela',
    reasonText: '8 Min menos',
    etaMinutes: 9,
    departureTime: '06:45',
    seatsFree: 12,
    seatsTotal: 30,
    busNumber: '4',
  },
};

export class SampleForYouRoutesSource implements ForYouRoutesSource {
  async getForYou(): Promise<ForYouRoutes> {
    return SAMPLE_FOR_YOU_ROUTES;
  }
}
