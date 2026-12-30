// Perfil público del conductor de un viaje: solo lo que un estudiante puede ver.
// OJO: DriverOut del backend trae datos sensibles (cédula, teléfono, número de licencia). No van en este modelo.
import type { RouteDetail } from './routeDetail';

export type DriverReview = {
  comment: string;
  authorName: string;
  /** Por ejemplo "ayer". */
  dateLabel: string;
};

export type DriverProfile = {
  name: string;
  isVerified: boolean;
  /** Promedio de 0 a 5, con un decimal; null si todavía no tiene calificaciones. */
  averageRating: number | null;
  reviewCount: number;
  /** Tipo de licencia, por ejemplo "D". No es el número. */
  licenseType: string;
  yearsAtUce: number;
  tripCount: number;
  onTimePercent: number;
  incidentCount: number;
  recentReview?: DriverReview;
  /** La ruta y el viaje que conduce hoy. */
  currentRoute: RouteDetail;
};
