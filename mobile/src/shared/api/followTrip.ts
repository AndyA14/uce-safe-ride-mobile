import { env } from '@shared/config/env';
import { ApiError } from './ApiError';
import { exchangeRefreshToken, httpClient } from './httpClient';
import { sessionToken } from './sessionManager';
import { getSessionId } from './tokenProvider';

type TripHandlers = {
  onMessage: (message: unknown) => void;
  onOpen?: () => void;
  onError: (error: Error) => void;
};

/** Devuelve la función de limpieza para usarla al salir de la pantalla. */
export function followTrip(tripId: string, handlers: TripHandlers): () => void {
  if (!tripId.trim() || tripId === '.' || tripId === '..') {
    throw new Error('Se necesita un identificador de viaje válido.');
  }

  const session = getSessionId();
  const path = `${env.wsBaseUrl}/tracking/trips/${encodeURIComponent(tripId)}/live`;
  let socket: WebSocket | undefined;
  let ping: ReturnType<typeof setInterval> | undefined;
  let retry: ReturnType<typeof setTimeout> | undefined;
  let attempts = 0;
  let renewed = false;
  let stopped = false;

  function stop() {
    if (stopped) return;
    stopped = true;
    clearTimeout(retry);
    clearInterval(ping);
    socket?.close();
  }

  function active() {
    if (getSessionId() !== session) stop();
    return !stopped;
  }

  function scheduleRetry(checkSession: boolean) {
    if (attempts >= 6) {
      stop();
      handlers.onError(new Error('No se pudo restablecer el canal del viaje.'));
      return;
    }
    const delay = Math.min(30_000, 1_000 * 2 ** attempts++);
    retry = setTimeout(() => {
      if (checkSession) void verifySession();
      else void connect();
    }, delay);
  }

  // Un rechazo antes de abrir el canal puede verse como un corte de red (1006).
  // Solo un 401 confirmado por HTTP justifica canjear el token en ese caso.
  async function verifySession() {
    if (!active()) return;
    try {
      await httpClient('/auth/me', { auth: true });
    } catch (error) {
      if (!active()) return;
      if (error instanceof ApiError && [401, 403].includes(error.status)) {
        stop();
        handlers.onError(error);
      } else {
        scheduleRetry(true);
      }
      return;
    }
    void connect();
  }

  async function connect(rejected?: string): Promise<void> {
    if (!active()) return;
    try {
      const token = await sessionToken(exchangeRefreshToken, rejected);
      if (!active()) return;

      // El contrato del backend exige el token en la URL. Evitar registrarla.
      const ws = new WebSocket(`${path}?token=${encodeURIComponent(token)}`);
      socket = ws;
      let opened = false;

      ws.onopen = () => {
        if (ws !== socket || !active()) return;
        opened = true;
        attempts = 0;
        ping = setInterval(() => {
          if (active() && ws.readyState === WebSocket.OPEN) ws.send('ping');
        }, 25_000);
        handlers.onOpen?.();
      };

      ws.onmessage = event => {
        if (ws !== socket || !active()) return;
        let message: unknown;
        try {
          message = JSON.parse(event.data);
        } catch {
          handlers.onError(new Error('Mensaje de viaje inválido.'));
          return;
        }
        renewed = false;
        handlers.onMessage(message);
      };

      ws.onclose = event => {
        if (ws !== socket) return;
        socket = undefined;
        clearInterval(ping);
        if (!active() || event.code === 1000) return;
        if (event.code === 1008) {
          // Un segundo rechazo seguido termina el intento, sin renovar en bucle.
          if (renewed) {
            stop();
            handlers.onError(new ApiError(401, 'authentication_failed', 'Canal no autorizado.'));
            return;
          }
          renewed = true;
          void connect(token);
          return;
        }
        scheduleRetry(!opened && event.code === 1006);
      };
    } catch (error) {
      if (!active()) return;
      stop();
      handlers.onError(error instanceof ApiError ? error : new Error('No se pudo abrir el canal.'));
    }
  }

  void connect();
  return stop;
}
