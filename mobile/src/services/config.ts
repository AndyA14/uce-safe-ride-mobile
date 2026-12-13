/**
 * Configuración de la app leída de variables de entorno.
 *
 * Expo solo expone a la app las variables que empiezan con EXPO_PUBLIC_ y las
 * reemplaza al compilar. Se definen en mobile/.env (copia de .env.example).
 */

/** Dirección del backend sin la barra final, por ejemplo http://192.168.1.10:8000. */
export const API_URL = (process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000').replace(/\/+$/, '');

/** Prefijo de todas las rutas de la API (coincide con API_PREFIX del backend). */
export const API_PREFIX = '/api/v1';

/** Tiempo máximo de espera de una petición, en milisegundos. */
export const REQUEST_TIMEOUT_MS = 15_000;
