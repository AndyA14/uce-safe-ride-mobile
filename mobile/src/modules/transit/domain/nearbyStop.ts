// Parada cercana al estudiante. Sigue a NearbyStopOut del backend (GET /stops/nearby), solo con lo que la app
// usa hoy: faltan la ubicación, la referencia y las rutas que pasan por ella.
export type NearbyStop = {
  id: string;
  name: string;
  /** distance_m en el backend. */
  distanceMeters: number;
  /** walk_minutes en el backend: a 80 m por minuto, redondeado hacia arriba. */
  walkMinutes: number;
};
