// Fuente de ejemplo de las paradas cercanas, sin red. Nombres y minutos del Figma (Estudiante/Inicio).
// Los metros no están en el Figma: son los minutos por 80 m, la velocidad que usa el backend.
import type { NearbyStopSource } from '../application/NearbyStopSource';
import type { NearbyStop } from '../domain/nearbyStop';

export const SAMPLE_NEARBY_STOPS: NearbyStop[] = [
  { id: 'sample-el-ejido', name: 'El Ejido', distanceMeters: 320, walkMinutes: 4 },
  // Cifras INVENTADAS y que no se muestran: el Figma pone "Tu destino" en lugar de los minutos.
  { id: 'sample-uce', name: 'Ciudadela UCE', distanceMeters: 480, walkMinutes: 6 },
  // No está en seed_demo.py.
  { id: 'sample-6-de-diciembre', name: '6 de Diciembre', distanceMeters: 720, walkMinutes: 9 },
];

export class SampleNearbyStopSource implements NearbyStopSource {
  async listNearby(): Promise<NearbyStop[]> {
    return SAMPLE_NEARBY_STOPS;
  }
}
