import { followTrip } from '@shared/api/followTrip';
import { httpClient } from '@shared/api/httpClient';
import { sessionToken } from '@shared/api/sessionManager';
import { getSessionId } from '@shared/api/tokenProvider';

jest.mock('@shared/config/env', () => ({
  env: { wsBaseUrl: 'wss://api.example.org/api/v1' },
}));
jest.mock('@shared/api/httpClient', () => ({
  exchangeRefreshToken: jest.fn(),
  httpClient: jest.fn(),
}));
jest.mock('@shared/api/sessionManager', () => ({ sessionToken: jest.fn() }));
jest.mock('@shared/api/tokenProvider', () => ({ getSessionId: jest.fn() }));

const original = globalThis.WebSocket;
const sockets: FakeSocket[] = [];
const handlers = { onMessage: jest.fn(), onOpen: jest.fn(), onError: jest.fn() };

class FakeSocket {
  static OPEN = 1;
  readyState = FakeSocket.OPEN;
  close = jest.fn();
  send = jest.fn();
  onopen = () => {};
  onclose: (event: { code: number }) => void = () => {};
  onmessage: (event: { data: string }) => void = () => {};

  constructor(readonly url: string) {
    sockets.push(this);
  }
}

beforeEach(() => {
  jest.useFakeTimers();
  jest.resetAllMocks();
  sockets.length = 0;
  globalThis.WebSocket = FakeSocket as unknown as typeof WebSocket;
  jest.mocked(getSessionId).mockReturnValue(1);
  jest.mocked(sessionToken).mockResolvedValue('abc+/=');
  jest.mocked(httpClient).mockResolvedValue({});
});

afterEach(() => {
  globalThis.WebSocket = original;
  jest.useRealTimers();
});

it('codifica la URL, entrega JSON, mantiene vivo el canal y limpia al salir', async () => {
  const stop = followTrip('viaje/1', handlers);
  await jest.advanceTimersByTimeAsync(0);
  const ws = sockets[0];
  expect(ws.url).toBe('wss://api.example.org/api/v1/tracking/trips/viaje%2F1/live?token=abc%2B%2F%3D');
  ws.onopen();
  ws.onmessage({ data: '{"type":"position"}' });
  expect(handlers.onMessage).toHaveBeenCalledWith({ type: 'position' });
  await jest.advanceTimersByTimeAsync(25_000);
  expect(ws.send).toHaveBeenCalledWith('ping');
  stop();
  stop();
  ws.onclose({ code: 1006 });
  await jest.advanceTimersByTimeAsync(60_000);
  expect(ws.close).toHaveBeenCalledTimes(1);
  expect(ws.send).toHaveBeenCalledTimes(1);
  expect(sockets).toHaveLength(1);
});

it('puede cancelarse antes de tener el token', async () => {
  const stop = followTrip('1', handlers);
  stop();
  await jest.advanceTimersByTimeAsync(0);
  expect(sockets).toHaveLength(0);
});

it('descarta mensajes de la sesión anterior al cambiar de cuenta', async () => {
  followTrip('1', handlers);
  await jest.advanceTimersByTimeAsync(0);
  jest.mocked(getSessionId).mockReturnValue(2);
  sockets[0].onmessage({ data: '{}' });
  expect(handlers.onMessage).not.toHaveBeenCalled();
  expect(sockets[0].close).toHaveBeenCalledTimes(1);
});

it('un 1008 pide otro token solo una vez ante rechazos consecutivos', async () => {
  followTrip('1', handlers);
  await jest.advanceTimersByTimeAsync(0);
  jest.mocked(sessionToken).mockResolvedValue('nuevo');
  sockets[0].onclose({ code: 1008 });
  await jest.advanceTimersByTimeAsync(0);
  expect(sessionToken).toHaveBeenLastCalledWith(expect.any(Function), 'abc+/=');
  expect(sockets[1].url).toContain('token=nuevo');
  sockets[1].onclose({ code: 1008 });
  await jest.advanceTimersByTimeAsync(60_000);
  expect(handlers.onError).toHaveBeenCalledWith(expect.objectContaining({ status: 401 }));
  expect(sockets).toHaveLength(2);
});

it('confirma la sesión por HTTP si recibe 1006 antes de conectar', async () => {
  const stop = followTrip('1', handlers);
  await jest.advanceTimersByTimeAsync(0);
  sockets[0].onclose({ code: 1006 });
  await jest.advanceTimersByTimeAsync(1_000);
  expect(httpClient).toHaveBeenCalledWith('/auth/me', { auth: true });
  expect(sockets).toHaveLength(2);
  stop();
});

it('si falla la red espera cada vez más y permite cancelar el reintento', async () => {
  jest.mocked(httpClient).mockRejectedValue(new Error('Sin red'));
  const stop = followTrip('1', handlers);
  await jest.advanceTimersByTimeAsync(0);
  sockets[0].onclose({ code: 1006 });
  await jest.advanceTimersByTimeAsync(2_999);
  expect(httpClient).toHaveBeenCalledTimes(1);
  await jest.advanceTimersByTimeAsync(1);
  expect(httpClient).toHaveBeenCalledTimes(2);
  stop();
  await jest.advanceTimersByTimeAsync(60_000);
  expect(httpClient).toHaveBeenCalledTimes(2);
  expect(sockets).toHaveLength(1);
});

it('avisa si llega JSON inválido sin mostrar el contenido recibido', async () => {
  const stop = followTrip('1', handlers);
  await jest.advanceTimersByTimeAsync(0);
  sockets[0].onmessage({ data: 'texto inválido' });
  expect(handlers.onError).toHaveBeenCalledWith(new Error('Mensaje de viaje inválido.'));
  expect(handlers.onMessage).not.toHaveBeenCalled();
  stop();
});
