// Lo que la pantalla de inicio muestra del estudiante, aparte del viaje en vivo y las paradas cercanas.
//
// Brechas con el backend: ningún endpoint entrega hoy la hora de salir de casa, los minutos hasta la parada,
// la parada de destino ni si hay notificaciones nuevas. GET /riders/me/for-you (ForYouOut) da las próximas
// salidas sugeridas (ruta, hora, asientos y motivo), que esta pantalla del Figma no muestra.

/** Cuándo salir de casa para alcanzar el bus. */
export type HomeDeparture = {
  /** Hora local, por ejemplo "06:20". */
  leaveAt: string;
  walkMinutes: number;
};

/** Accesos directos del Figma. El id decide el ícono y la flecha. */
export type HomeShortcut = {
  id: 'route-assistant' | 'driver-schedules';
  title: string;
  description: string;
};

export type StudentHome = {
  firstName: string;
  hasNewNotifications: boolean;
  departure: HomeDeparture;
  /** Id de la parada (NearbyStop) adonde va el estudiante. Sin destino, undefined. */
  destinationStopId?: string;
  shortcuts: HomeShortcut[];
};
