import * as SecureStore from 'expo-secure-store';
import { httpClient } from '@shared/api/httpClient';
import { clearTokens, getAccessToken, saveTokens } from '@shared/api/tokenProvider';

jest.mock('@shared/config/env', () => ({
  env: { apiBaseUrl: 'https://api.example.org/api/v1' },
}));

jest.mock('expo-secure-store', () => ({
  getItemAsync: jest.fn(),
  setItemAsync: jest.fn(),
  deleteItemAsync: jest.fn(),
}));

const store = jest.mocked(SecureStore);
const nextPair = { access_token: 'nuevo', refresh_token: 'r2' };
const profile = () => httpClient('/auth/me', { auth: true });

function json(status: number, body: unknown = {}) {
  return new Response(JSON.stringify(body), { status });
}

beforeEach(async () => {
  jest.resetAllMocks();
  store.getItemAsync.mockResolvedValue('r1');
  store.setItemAsync.mockResolvedValue(undefined);
  store.deleteItemAsync.mockResolvedValue(undefined);
  await saveTokens({ accessToken: 'anterior', refreshToken: 'r1' });
  jest.clearAllMocks();
});

afterEach(() => {
  jest.restoreAllMocks();
});

it('dos peticiones con 401 comparten la renovación y usan el acceso nuevo', async () => {
  const request = jest.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
    if (String(url).endsWith('/auth/refresh')) return json(200, nextPair);
    const token = new Headers(init?.headers).get('Authorization');
    return token === 'Bearer nuevo' ? json(200, { ok: true }) : json(401);
  });

  const results = await Promise.all([
    profile(),
    httpClient('/notifications/me', { auth: true }),
  ]);

  expect(results).toEqual([{ ok: true }, { ok: true }]);
  const renewals = request.mock.calls.filter(([url]) => String(url).endsWith('/auth/refresh'));
  expect(renewals).toHaveLength(1);
  expect(renewals[0][1]).toMatchObject({
    method: 'POST',
    body: JSON.stringify({ refresh_token: 'r1' }),
  });
  expect(renewals[0][1]?.headers).not.toHaveProperty('Authorization');
  expect(request).toHaveBeenCalledTimes(5);
  expect(store.setItemAsync).toHaveBeenCalledWith(expect.any(String), 'r2');
});

it('si el reintento también devuelve 401, se detiene', async () => {
  const request = jest.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(json(401))
    .mockResolvedValueOnce(json(200, nextPair))
    .mockResolvedValueOnce(json(401));
  await expect(profile()).rejects.toMatchObject({ status: 401 });
  expect(request).toHaveBeenCalledTimes(3);
});

it('borra la sesión si el servidor rechaza la renovación', async () => {
  const request = jest.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(json(401))
    .mockResolvedValueOnce(json(401));
  await expect(profile()).rejects.toMatchObject({ status: 401 });
  expect(getAccessToken()).toBeNull();
  expect(store.deleteItemAsync).toHaveBeenCalledTimes(1);
  expect(request).toHaveBeenCalledTimes(2);
});

it('un 503 permite volver a intentarlo más tarde', async () => {
  jest.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(json(401))
    .mockResolvedValueOnce(json(503))
    .mockResolvedValueOnce(json(401))
    .mockResolvedValueOnce(json(200, nextPair))
    .mockResolvedValueOnce(json(200, { ok: true }));
  await expect(profile()).rejects.toMatchObject({ status: 503 });
  expect(store.deleteItemAsync).not.toHaveBeenCalled();
  await expect(profile()).resolves.toEqual({ ok: true });
});

it('un 403 conserva el error y no renueva', async () => {
  const request = jest.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json(403));
  await expect(profile()).rejects.toMatchObject({ status: 403 });
  expect(request).toHaveBeenCalledTimes(1);
});

it('el 401 del login público no renueva', async () => {
  const request = jest.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json(401));
  await expect(httpClient('/auth/login', { method: 'POST' }))
    .rejects.toMatchObject({ status: 401 });
  expect(request).toHaveBeenCalledTimes(1);
  expect(store.getItemAsync).not.toHaveBeenCalled();
});

it('restaura el acceso si solo queda la renovación en el teléfono', async () => {
  await clearTokens();
  store.getItemAsync.mockResolvedValue('r1');
  const request = jest.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(json(200, nextPair))
    .mockResolvedValueOnce(json(200, { ok: true }));
  await expect(profile()).resolves.toEqual({ ok: true });
  expect(request.mock.calls[0][0]).toEqual(expect.stringMatching(/\/auth\/refresh$/));
  expect(getAccessToken()).toBe('nuevo');
});

it('sin ningún token no intenta llamar al backend', async () => {
  await clearTokens();
  store.getItemAsync.mockResolvedValue(null);
  const request = jest.spyOn(globalThis, 'fetch').mockRejectedValue(new Error('Red'));
  await expect(profile()).rejects.toMatchObject({ code: 'session_expired' });
  expect(request).not.toHaveBeenCalled();
});

it('un 401 tardío aprovecha la renovación que ya terminó', async () => {
  let finish!: (response: Response) => void;
  const late = new Promise<Response>(resolve => { finish = resolve; });
  const request = jest.spyOn(globalThis, 'fetch')
    .mockReturnValueOnce(late)
    .mockResolvedValueOnce(json(401))
    .mockResolvedValueOnce(json(200, nextPair))
    .mockResolvedValueOnce(json(200))
    .mockResolvedValueOnce(json(200));

  const slow = profile();
  await profile();
  finish(json(401));
  await slow;
  expect(request).toHaveBeenCalledTimes(5);
  expect(store.getItemAsync).toHaveBeenCalledTimes(1);
  expect(request.mock.calls[4][1]?.headers).toMatchObject({ Authorization: 'Bearer nuevo' });
});

it('no reactiva la sesión si el usuario sale durante la renovación', async () => {
  jest.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(json(401))
    .mockImplementationOnce(async () => {
      await clearTokens();
      return json(200, nextPair);
    });
  await expect(profile()).rejects.toMatchObject({ code: 'session_changed' });
  expect(getAccessToken()).toBeNull();
  expect(store.setItemAsync).not.toHaveBeenCalled();
});

it('si falta el nuevo refresh_token no reutiliza el anterior', async () => {
  jest.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(json(401))
    .mockResolvedValueOnce(json(200, { access_token: 'nuevo' }));
  await expect(profile()).rejects.toMatchObject({ code: 'session_expired' });
  expect(store.setItemAsync).not.toHaveBeenCalled();
  expect(store.deleteItemAsync).toHaveBeenCalledTimes(1);
});

it('si falla SecureStore después del canje, descarta el token ya usado', async () => {
  store.setItemAsync.mockRejectedValueOnce(new Error('Error de escritura'));
  jest.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(json(401))
    .mockResolvedValueOnce(json(200, nextPair));
  await expect(profile()).rejects.toThrow('Error de escritura');
  expect(getAccessToken()).toBeNull();
  expect(store.deleteItemAsync).toHaveBeenCalledTimes(1);
});

it('no repite una petición de la cuenta anterior con la cuenta nueva', async () => {
  const request = jest.spyOn(globalThis, 'fetch').mockImplementationOnce(async () => {
    await saveTokens({ accessToken: 'otro', refreshToken: 'otra-renovacion' });
    return json(401);
  });
  await expect(profile()).rejects.toMatchObject({ code: 'session_changed' });
  expect(getAccessToken()).toBe('otro');
  expect(request).toHaveBeenCalledTimes(1);
});
