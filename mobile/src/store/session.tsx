/**
 * Contexto de sesión: quién está conectado y las acciones de iniciar y cerrar sesión.
 *
 * Al abrir la app recupera el token guardado y comprueba con el backend que sigue siendo
 * válido. Cualquier pantalla puede leer la sesión con `useSession()`.
 */
import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';

import { setAccessToken, setUnauthorizedHandler } from '@/services/api';
import { fetchCurrentUser, login } from '@/services/auth';
import { unregisterDevice } from '@/services/push';
import { clearSession, loadAccessToken, saveAccessToken } from '@/services/session-storage';
import type { User } from '@/types/api';

/**
 * Estado de la sesión:
 * - loading: todavía se está leyendo el token guardado (se muestra la carga).
 * - signedOut: no hay sesión (se muestra el inicio de sesión).
 * - signedIn: hay usuario (se muestran las pantallas de la app).
 */
export type SessionStatus = 'loading' | 'signedOut' | 'signedIn';

/** Lo que el contexto ofrece a las pantallas. */
interface SessionValue {
  status: SessionStatus;
  /** Usuario conectado (null si no hay sesión). */
  user: User | null;
  /** Inicia sesión; lanza ApiError si las credenciales no son válidas. */
  signIn: (email: string, password: string) => Promise<void>;
  /** Cierra la sesión y borra los datos guardados. */
  signOut: () => Promise<void>;
}

const SessionContext = createContext<SessionValue | null>(null);

/** Proveedor que envuelve toda la app (se usa en el layout raíz). */
export function SessionProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<SessionStatus>('loading');
  const [user, setUser] = useState<User | null>(null);

  /** Olvida la sesión en memoria y en el almacenamiento seguro. */
  const forget = useCallback(async () => {
    setAccessToken(null);
    setUser(null);
    setStatus('signedOut');
    await clearSession();
  }, []);

  // Al abrir la app: recupera el token guardado y valida que el backend lo acepte.
  useEffect(() => {
    let cancelled = false;
    (async () => {
      const token = await loadAccessToken();
      if (!token) {
        if (!cancelled) setStatus('signedOut');
        return;
      }
      setAccessToken(token);
      try {
        const current = await fetchCurrentUser();
        if (!cancelled) {
          setUser(current);
          setStatus('signedIn');
        }
      } catch {
        // Token vencido, cuenta desactivada o sin conexión: se pide iniciar sesión de nuevo.
        if (!cancelled) await forget();
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [forget]);

  // Si cualquier petición responde 401, la sesión ya no sirve: se cierra.
  useEffect(() => {
    setUnauthorizedHandler(() => void forget());
    return () => setUnauthorizedHandler(null);
  }, [forget]);

  const signIn = useCallback(async (email: string, password: string) => {
    const response = await login(email, password);
    setAccessToken(response.access_token);
    await saveAccessToken(response.access_token);
    setUser(response.user);
    setStatus('signedIn');
  }, []);

  const signOut = useCallback(async () => {
    // Primero se da de baja el teléfono (todavía con el token válido) para que no le
    // lleguen avisos de esta cuenta a quien use el teléfono después.
    await unregisterDevice();
    await forget();
  }, [forget]);

  // Memoriza el valor para no volver a dibujar todas las pantallas en cada render.
  const value = useMemo(() => ({ status, user, signIn, signOut }), [status, user, signIn, signOut]);
  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

/** Devuelve la sesión actual. Debe usarse dentro de <SessionProvider>. */
export function useSession(): SessionValue {
  const value = useContext(SessionContext);
  if (!value) throw new Error('useSession debe usarse dentro de <SessionProvider>');
  return value;
}
