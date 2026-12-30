// Fuente de ejemplo del perfil del conductor, sin red. Textos y cifras del Figma (Estudiante/Perfil del conductor).
// La ruta y el viaje salen de la RouteDetailSource que recibe: el mismo Bus 12 que en Detalle de ruta.
import type { DriverProfileSource } from '../application/DriverProfileSource';
import type { RouteDetailSource } from '../application/RouteDetailSource';
import type { DriverProfile } from '../domain/driverProfile';

/** También en Buses de la ruta. */
export const SAMPLE_DRIVER_NAME = 'Carlos Patiño';

const SAMPLE_DRIVER: Omit<DriverProfile, 'currentRoute'> = {
  // Saldrán del backend: GET /ratings/drivers/{driver_id} (average y count), con TripOut.driver_id.
  averageRating: 4.9,
  reviewCount: 128,
  // Brechas: el backend no entrega nada de esto a un estudiante.
  name: SAMPLE_DRIVER_NAME,
  isVerified: true,
  licenseType: 'D',
  yearsAtUce: 6,
  tripCount: 312,
  onTimePercent: 98,
  incidentCount: 0,
  // "recent" de GET /ratings/drivers/{driver_id} solo llega al propio conductor y a los administradores.
  recentReview: { comment: 'Siempre espera en la parada', authorName: 'Valeria', dateLabel: 'ayer' },
};

export class SampleDriverProfileSource implements DriverProfileSource {
  constructor(private readonly routeDetailSource: RouteDetailSource) {}

  watch(routeId: string, busNumber: string, callback: (profile: DriverProfile | null) => void): () => void {
    // Solo Ruta Norte tiene detalle, y de sus buses solo el del viaje en vivo tiene perfil en el Figma.
    return this.routeDetailSource.watch(routeId, (currentRoute) =>
      callback(currentRoute?.trip.busNumber === busNumber ? { ...SAMPLE_DRIVER, currentRoute } : null),
    );
  }
}
