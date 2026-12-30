// Estado de un viaje y de su bus. Los valores son los del backend (TripOut.status y TripOut.bus_status), con otros nombres.

/** SCHEDULED, IN_PROGRESS, COMPLETED y CANCELLED. */
export type TripStatus = 'scheduled' | 'inProgress' | 'completed' | 'cancelled';

/** Lo que marca el conductor: DEPARTING, ON_ROUTE, ALMOST_FULL, FULL y AT_UCE. */
export type BusStatus = 'departing' | 'onRoute' | 'almostFull' | 'full' | 'atCampus';
