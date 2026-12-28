// Saludo según la hora. Lógica pura.
// Desviación: el Figma solo trae "Buenos días". Los otros dos saludos y los cortes de hora son decisión propia.
const MORNING_START = 5;
const AFTERNOON_START = 12;
const NIGHT_START = 19;

export type Greeting = 'Buenos días' | 'Buenas tardes' | 'Buenas noches';

/** `hour`: hora local del teléfono, de 0 a 23. */
export function getGreeting(hour: number): Greeting {
  if (hour >= MORNING_START && hour < AFTERNOON_START) return 'Buenos días';
  if (hour >= AFTERNOON_START && hour < NIGHT_START) return 'Buenas tardes';
  return 'Buenas noches';
}
