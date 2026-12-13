/**
 * Tipos de los datos que devuelve el backend (los mismos nombres que sus esquemas Pydantic).
 * Las fechas llegan como texto ISO 8601 en UTC.
 */

/** Roles de usuario del sistema. */
export type Role = 'STUDENT' | 'DRIVER' | 'ADMIN';

/** Usuario autenticado (UserOut en el backend). */
export interface User {
  id: string;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

/** Respuesta de POST /auth/login (TokenOut). */
export interface LoginResponse {
  /** JWT que se envía en la cabecera Authorization de las demás peticiones. */
  access_token: string;
  token_type: 'bearer';
  /** Segundos de validez del token. */
  expires_in: number;
  user: User;
}

/** Tipos de aviso que genera el backend. */
export type NotificationKind =
  | 'TRIP_ASSIGNED'
  | 'SEAT_RESERVED'
  | 'TRIP_STARTED'
  | 'TRIP_CANCELLED'
  | 'TRIP_MISSED'
  | 'GENERAL';

/** Aviso de la bandeja (NotificationOut). */
export interface AppNotification {
  id: string;
  kind: NotificationKind;
  title: string;
  body: string;
  /** Datos extra, por ejemplo { trip_id: "..." }. */
  data: Record<string, string>;
  created_at: string;
  read_at: string | null;
}

/** Respuesta de GET /notifications/me (InboxOut). */
export interface Inbox {
  unread: number;
  items: AppNotification[];
}

/** Sistemas operativos que acepta el registro de teléfonos. */
export type DevicePlatform = 'android' | 'ios';

/** Teléfono registrado para push (PushDeviceOut). */
export interface PushDevice {
  id: string;
  platform: DevicePlatform;
  registered_at: string;
  last_seen_at: string;
}
