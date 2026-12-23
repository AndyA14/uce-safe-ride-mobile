import * as SecureStore from 'expo-secure-store';

const REFRESH_KEY = 'uce_safe_ride.refresh_token';

type SessionTokens = {
  accessToken: string;
  refreshToken: string;
};

let accessToken: string | null = null;
// Cambia al iniciar o cerrar sesión. Renovar mantiene la misma sesión.
let sessionId = 0;
let pendingWrite = Promise.resolve();
let canReadStoredToken = true;

export function getSessionId(): number {
  return sessionId;
}

export function getAccessToken(): string | null {
  return accessToken;
}

export async function getRefreshToken(): Promise<string | null> {
  await pendingWrite;
  if (!canReadStoredToken) return null;
  return SecureStore.getItemAsync(REFRESH_KEY);
}

// Así un borrado solicitado durante una escritura se ejecuta después de ella.
function enqueueWrite(write: () => Promise<void>): Promise<void> {
  const result = pendingWrite.then(write);
  pendingWrite = result.catch(() => undefined);
  return result;
}

export function saveTokens(tokens: SessionTokens, renewingId?: number): Promise<void> {
  if (renewingId === undefined) {
    sessionId++;
    accessToken = null;
    canReadStoredToken = false;
  }
  const id = renewingId ?? sessionId;

  return enqueueWrite(async () => {
    if (id !== sessionId) return;
    await SecureStore.setItemAsync(REFRESH_KEY, tokens.refreshToken);
    if (id === sessionId) {
      accessToken = tokens.accessToken;
      canReadStoredToken = true;
    }
  });
}

export function clearTokens(): Promise<void> {
  sessionId++;
  accessToken = null;
  const id = sessionId;
  canReadStoredToken = false;
  return enqueueWrite(async () => {
    await SecureStore.deleteItemAsync(REFRESH_KEY);
    if (id === sessionId) canReadStoredToken = true;
  });
}
