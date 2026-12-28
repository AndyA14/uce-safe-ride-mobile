// Fuente de ejemplo del inicio del estudiante, sin red. Textos y cifras del Figma (Estudiante/Inicio).
import type { StudentHomeSource } from '../application/StudentHomeSource';
import type { StudentHome } from '../domain/studentHome';

export const SAMPLE_STUDENT_HOME: StudentHome = {
  firstName: 'Andrés',
  hasNewNotifications: true,
  // Hora fija: no sigue al bus de ejemplo.
  departure: { leaveAt: '06:20', walkMinutes: 4 },
  // "Ciudadela UCE" en SampleNearbyStopSource (módulo transit).
  destinationStopId: 'sample-uce',
  shortcuts: [
    { id: 'route-assistant', title: 'Asistente de rutas', description: '¿Cómo llego a mi facultad?' },
    { id: 'driver-schedules', title: 'Horarios de conductores', description: 'Todos los turnos y los que sigues' },
  ],
};

export class SampleStudentHomeSource implements StudentHomeSource {
  async getHome(): Promise<StudentHome> {
    return SAMPLE_STUDENT_HOME;
  }
}
