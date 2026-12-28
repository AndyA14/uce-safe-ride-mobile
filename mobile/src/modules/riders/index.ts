// API pública del módulo riders: lo demás se importa desde '@modules/riders'.
export { StudentHomeScreen } from './presentation/StudentHomeScreen';
export type { StudentHomeScreenProps } from './presentation/StudentHomeScreen';
export type { StudentHomeSource } from './application/StudentHomeSource';
export type * from './domain/studentHome';
// Datos de ejemplo: app/ los conecta a la pantalla hasta que exista el adaptador del backend.
export { SampleStudentHomeSource } from './infrastructure/SampleStudentHomeSource';
export { StudentOfflineScreen } from './presentation/StudentOfflineScreen';
