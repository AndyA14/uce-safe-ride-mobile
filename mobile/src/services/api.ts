/**
 * Cliente HTTP del backend.
 *
 * Centraliza la URL base, el token de acceso, el tiempo de espera y la conversión de
 * errores, para que las pantallas solo llamen a funciones como `api.get('/auth/me')`.
 */
import { API_PREFIX, API_URL, REQUEST_TIMEOUT_MS } from './config';

/** Error de la API con el código HTTP y un mensaje listo para mostrar al usuario. */
export class ApiError extends Error {
  constructor(
    /** Código HTTP (0 si no hubo respuesta: sin conexión o tiempo agotado). */
    public readonly status: number,
    message: string,
    /** Código de error del backend, por ejemplo "authentication_failed". */
    public readonly code?: string,
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

/** Token de acceso actual. Lo fija el contexto de sesión al iniciar o cerrar sesión. */
let accessToken: string | null = null;

/** Función que se llama cuando el backend responde 401 (token vencido o cuenta desactivada). */
let onUnauthorized: (() => void) | null = null;

/** Guarda el token que se enviará en las peticiones siguientes (null al cerrar sesión). */
export function setAccessToken(token: string | null): void {
  accessToken = token;
}

/** Registra qué hacer cuando la sesión deja de ser válida (normalmente, cerrar sesión). */
export function setUnauthorizedHandler(handler: (() => void) | null): void {
  onUnauthorized = handler;
}

/**
 * Extrae un mensaje legible del cuerpo de error del backend.
 * - Errores de dominio: {"error": "...", "detail": "mensaje"}.
 * - Errores de validación de FastAPI: {"detail": [{"msg": "..."}, ...]}.
 */
function messageFrom(body: unknown, fallback: string): { message: string; code?: string } {
  if (body && typeof body === 'object' && 'detail' in body) {
    const { detail, error } = body as { detail: unknown; error?: string };
    if (typeof detail === 'string') return { message: detail, code: error };
    if (Array.isArray(detail) && detail[0]?.msg) return { message: String(detail[0].msg), code: 'validation_error' };
  }
  return { message: fallback };
}

/** Opciones de una petición. */
interface RequestOptions {
  method?: 'GET' | 'POST' | 'PATCH' | 'PUT' | 'DELETE';
  /** Cuerpo que se envía como JSON. */
  body?: unknown;
  /** false para peticiones sin token (por ejemplo, el inicio de sesión). */
  auth?: boolean;
}

/**
 * Hace una petición al backend y devuelve el JSON de la respuesta.
 * Lanza ApiError si la respuesta no es 2xx, si no hay conexión o si se agota el tiempo.
 */
export async function request<T>(path: string, { method = 'GET', body, auth = true }: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' };
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  if (auth && accessToken) headers.Authorization = `Bearer ${accessToken}`;

  // Cancela la petición si el servidor no responde a tiempo.
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  let response: Response;
  try {
    response = await fetch(`${API_URL}${API_PREFIX}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: controller.signal,
    });
  } catch {
    throw new ApiError(0, 'No se pudo conectar con el servidor. Revisa tu conexión a internet.');
  } finally {
    clearTimeout(timeout);
  }

  // 204 No Content: la operación salió bien pero no hay cuerpo.
  if (response.status === 204) return undefined as T;

  const data: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const { message, code } = messageFrom(data, `Error ${response.status} del servidor`);
    // Un 401 en una petición autenticada significa que la sesión ya no sirve.
    if (response.status === 401 && auth) onUnauthorized?.();
    throw new ApiError(response.status, message, code);
  }
  return data as T;
}

/** Atajos por método HTTP. */
export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown, auth = true) => request<T>(path, { method: 'POST', body, auth }),
  delete: <T = void>(path: string) => request<T>(path, { method: 'DELETE' }),
};
