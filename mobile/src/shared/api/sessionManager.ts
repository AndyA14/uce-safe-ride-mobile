import { ApiError } from './ApiError';
import {
  clearTokens,
  getAccessToken,
  getRefreshToken,
  getSessionId,
  saveTokens,
} from './tokenProvider';

type Exchange = (refreshToken: string) => Promise<unknown>;

let refreshing: { id: number; promise: Promise<string> } | undefined;

function requireSameSession(id: number): void {
  if (id !== getSessionId()) {
    throw new ApiError(401, 'session_changed', 'La sesión cambió.');
  }
}

async function renew(id: number, exchange: Exchange): Promise<string> {
  const refreshToken = await getRefreshToken();
  requireSameSession(id);
  if (!refreshToken) {
    await clearTokens();
    throw new ApiError(401, 'session_expired', 'Inicia sesión de nuevo.');
  }

  let data: unknown;
  try {
    data = await exchange(refreshToken);
  } catch (error) {
    requireSameSession(id);
    if (error instanceof ApiError && error.status === 401) {
      await clearTokens();
    }
    throw error;
  }

  requireSameSession(id);
  if (
    !data || typeof data !== 'object' ||
    !('access_token' in data) || typeof data.access_token !== 'string' ||
    !data.access_token.trim() ||
    !('refresh_token' in data) || typeof data.refresh_token !== 'string' ||
    !data.refresh_token.trim()
  ) {
    // El servidor pudo haber consumido el token anterior.
    await clearTokens();
    throw new ApiError(401, 'session_expired', 'Inicia sesión de nuevo.');
  }

  try {
    await saveTokens({
      accessToken: data.access_token,
      refreshToken: data.refresh_token,
    }, id);
  } catch (error) {
    // El token antiguo ya se canjeó y no debe volver a usarse.
    if (id === getSessionId()) await clearTokens();
    throw error;
  }
  requireSameSession(id);
  return data.access_token;
}

function refreshOnce(id: number, exchange: Exchange): Promise<string> {
  if (refreshing?.id === id) return refreshing.promise;

  const promise = renew(id, exchange).finally(() => {
    if (refreshing?.id === id) refreshing = undefined;
  });
  refreshing = { id, promise };
  return promise;
}

// HTTP y WebSocket comparten el mismo canje, incluso si el rechazo llega tarde.
export async function sessionToken(exchange: Exchange, rejected?: string): Promise<string> {
  const id = getSessionId();
  const current = getAccessToken();
  if (current && current !== rejected) return current;
  const token = await refreshOnce(id, exchange);
  requireSameSession(id);
  return token;
}

// La operación se ejecuta una vez y, solo si el acceso expiró, se reintenta una vez.
export async function withSession<T>(
  request: (accessToken: string) => Promise<T>,
  exchange: Exchange,
): Promise<T> {
  const id = getSessionId();
  const token = getAccessToken();
  if (token) {
    try {
      const result = await request(token);
      requireSameSession(id);
      return result;
    } catch (error) {
      if (!(error instanceof ApiError) || error.status !== 401) throw error;
      requireSameSession(id);
    }
  }

  const accessToken = await sessionToken(exchange, token ?? undefined);
  requireSameSession(id);
  const result = await request(accessToken);
  requireSameSession(id);
  return result;
}
