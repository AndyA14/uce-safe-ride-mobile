// De dónde salen los datos de inicio del estudiante. Hoy la implementa SampleStudentHomeSource (datos de ejemplo).
// El adaptador real queda pendiente de lo que falta en el backend (ver domain/studentHome.ts).
import type { StudentHome } from '../domain/studentHome';

export interface StudentHomeSource {
  getHome(): Promise<StudentHome>;
}
