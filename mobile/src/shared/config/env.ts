// Configuración de entorno de la app: único lugar que lee variables de entorno.
// El resto del código importa `env` y no usa `process.env` directamente.

const API_PREFIX = '/api/v1';

function readApiUrl(): string {
  // Expo reemplaza esta expresión al compilar, por eso debe escribirse completa
  // (no funciona con process.env[nombre] ni desestructurando process.env).
  const value = process.env.EXPO_PUBLIC_API_URL?.trim();

  if (!value) {
    throw new Error(
      'Falta la variable EXPO_PUBLIC_API_URL. Copia .env.example a .env en la carpeta mobile/ y reinicia Expo.',
    );
  }

  // Sin barra final, para no generar rutas con doble barra.
  return value.replace(/\/+$/, '');
}

const apiUrl = readApiUrl();

// Convierte la URL del servidor en su equivalente WebSocket:
// http:// pasa a ws:// y https:// pasa a wss:// (el resto queda igual).
function toWebSocketUrl(url: string): string {
  return url.replace(/^http(s?):\/\//i, 'ws$1://');
}

export const env = {
  /** URL del servidor, sin barra final. Ejemplo: http://localhost:8000 */
  apiUrl,
  /** URL base de los endpoints del backend. Ejemplo: http://localhost:8000/api/v1 */
  apiBaseUrl: `${apiUrl}${API_PREFIX}`,
  /** URL base del canal en vivo (WebSocket) del backend. Ejemplo: ws://localhost:8000/api/v1 */
  wsBaseUrl: `${toWebSocketUrl(apiUrl)}${API_PREFIX}`,
} as const;
