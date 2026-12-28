import * as SecureStore from 'expo-secure-store';
import { auth } from '@app/session/auth';
import { clearTokens, getAccessToken, saveTokens } from '@shared/api/tokenProvider';

jest.mock('@shared/config/env', () => ({
    env: { apiBaseUrl: 'https://example.org/api/v1' },
}));
jest.mock('expo-secure-store', () => ({
    getItemAsync: jest.fn(),
    setItemAsync: jest.fn(),
    deleteItemAsync: jest.fn(),
}));

const store = jest.mocked(SecureStore);
const credentials = { email: 'ana@uce.edu.ec', password: ' ejemplo123 ' };
const dto = {
    id: '33eaeaff-d230-4a41-ad20-8af124677333',
    email: credentials.email,
    full_name: 'Ana Ruiz',
    role: 'STUDENT',
    is_active: true,
    created_at: '2026-12-20T15:00:00Z',
};
const user = {
    id: dto.id,
    email: dto.email,
    fullName: 'Ana Ruiz',
    role: 'STUDENT',
    isActive: true,
    createdAt: dto.created_at,
};
const login = { user: dto, access_token: 'access-1', refresh_token: 'refresh-1' };
let stored: string | null;
let request: jest.SpiedFunction<typeof fetch>;

function json(body: unknown, status = 200) {
    return new Response(JSON.stringify(body), { status });
}

beforeEach(async () => {
    jest.resetAllMocks();
    store.getItemAsync.mockImplementation(async () => stored);
    store.setItemAsync.mockImplementation(async (_, value) => { stored = value; });
    store.deleteItemAsync.mockImplementation(async () => { stored = null; });
    await clearTokens();
    jest.clearAllMocks();
    request = jest.spyOn(globalThis, 'fetch').mockRejectedValue(new Error('Solicitud inesperada'));
});

afterEach(() => {
    jest.restoreAllMocks();
});

describe('registro e inicio de sesión', () => {
    it('registra con full_name, sin rol ni sesión automática', async () => {
        request.mockResolvedValueOnce(json(dto, 201));
        const input = { ...credentials, fullName: ' Ana Ruiz ', role: 'ADMIN' };

        await expect(auth.register(input)).resolves.toStrictEqual(user);
        expect(request).toHaveBeenCalledTimes(1);
        expect(request.mock.calls[0][0]).toBe('https://example.org/api/v1/auth/register');
        expect(request.mock.calls[0][1]?.method).toBe('POST');
        expect(JSON.parse(String(request.mock.calls[0][1]?.body))).toEqual({
            ...credentials, full_name: 'Ana Ruiz',
        });
        expect(store.setItemAsync).not.toHaveBeenCalled();
        expect(getAccessToken()).toBeNull();
    });

    it('conserva el error del servidor si el correo ya existe', async () => {
        request.mockResolvedValueOnce(json({
            error: 'already_exists', detail: 'Ya existe una cuenta con ese correo',
        }, 409));
        await expect(auth.register({ ...credentials, fullName: 'Ana Ruiz' }))
            .rejects.toMatchObject({
                status: 409, code: 'already_exists', message: 'Ya existe una cuenta con ese correo',
            });
    });

    it('entrega solo el perfil y guarda cada token en su destino', async () => {
        request.mockResolvedValueOnce(json(login));
        await expect(auth.login(credentials)).resolves.toStrictEqual({ user });
        expect(request.mock.calls[0][0]).toBe('https://example.org/api/v1/auth/login');
        const options = request.mock.calls[0][1];
        expect(options?.method).toBe('POST');
        expect(options?.headers).not.toHaveProperty('Authorization');
        expect(JSON.parse(String(options?.body))).toEqual(credentials);
        expect(getAccessToken()).toBe('access-1');
        expect(stored).toBe('refresh-1');
    });

    it.each([
        ['rol desconocido', { ...login, user: { ...dto, role: 'GUEST' } }],
        ['perfil incompleto', { ...login, user: { ...dto, is_active: 'true' } }],
        ['acceso vacío', { ...login, access_token: ' ' }],
        ['renovación ausente', { ...login, refresh_token: null }],
    ] as const)('rechaza un login con %s antes de guardar credenciales', async (_, response) => {
        request.mockResolvedValueOnce(json(response));
        await expect(auth.login(credentials)).rejects.toThrow('Respuesta de');
        expect(store.setItemAsync).not.toHaveBeenCalled();
        expect(getAccessToken()).toBeNull();
    });

    it('ignora el primer login si ya se inició otro intento', async () => {
        request.mockImplementationOnce(async () => {
            // El segundo intento falla y no cambia el identificador de sesión.
            await expect(auth.login({ ...credentials, email: 'otra@uce.edu.ec' }))
                .rejects.toMatchObject({ status: 401 });
            return json(login);
        }).mockResolvedValueOnce(json({ detail: 'Credenciales incorrectas' }, 401));

        await expect(auth.login(credentials)).rejects.toMatchObject({ code: 'session_changed' });
        expect(store.setItemAsync).not.toHaveBeenCalled();
    });

    it('descarta una respuesta de login posterior al cierre', async () => {
        request.mockImplementationOnce(async () => {
            await auth.logout();
            return json(login);
        });
        await expect(auth.login(credentials)).rejects.toMatchObject({ code: 'session_changed' });
        expect(stored).toBeNull();
        expect(getAccessToken()).toBeNull();
    });
});

describe('renovación y cierre', () => {
    it('dos renovaciones simultáneas comparten un canje y consultan el perfil con el nuevo acceso', async () => {
        await saveTokens({ accessToken: 'anterior', refreshToken: 'anterior-r' });
        request.mockImplementation(async url =>
            String(url).endsWith('/auth/refresh') ? json(login) : json(dto),
        );
        const sessions = await Promise.all([auth.refreshSession(), auth.refreshSession()]);
        expect(sessions).toEqual([{ user }, { user }]);
        const calls = request.mock.calls;
        expect(calls).toHaveLength(3);
        expect(calls[0][0]).toMatch(/\/auth\/refresh$/);
        expect(JSON.parse(String(calls[0][1]?.body))).toEqual({ refresh_token: 'anterior-r' });
        for (const [url, options] of calls.slice(1)) {
            expect(url).toMatch(/\/auth\/me$/);
            expect(options?.headers).toMatchObject({ Authorization: 'Bearer access-1' });
        }
        expect(stored).toBe('refresh-1');
    });

    it('recupera la sesión cuando solo queda el token de renovación', async () => {
        stored = 'previo';
        request.mockResolvedValueOnce(json(login)).mockResolvedValueOnce(json(dto));
        await expect(auth.refreshSession()).resolves.toEqual({ user });
        expect(getAccessToken()).toBe('access-1');
        expect(stored).toBe('refresh-1');
    });

    it('descarta el perfil de la sesión anterior si se cambia de cuenta', async () => {
        stored = 'previo';
        request.mockResolvedValueOnce(json(login)).mockImplementationOnce(async () => {
            await saveTokens({ accessToken: 'otra', refreshToken: 'otra-r' });
            return json(dto);
        });
        await expect(auth.refreshSession()).rejects.toMatchObject({ code: 'session_changed' });
        expect(getAccessToken()).toBe('otra');
        expect(stored).toBe('otra-r');
    });

    it('borra las credenciales cuando el servidor rechaza el canje', async () => {
        stored = 'vencido';
        request.mockResolvedValueOnce(json({ detail: 'Sesión vencida.' }, 401));
        await expect(auth.refreshSession()).rejects.toMatchObject({ status: 401 });
        expect(stored).toBeNull();
        expect(request).toHaveBeenCalledTimes(1);
    });

    it('mantiene la sesión para reintentar tras un fallo de red al renovar', async () => {
        stored = 'vigente';
        request.mockRejectedValueOnce(new Error('Sin conexión'));
        await expect(auth.refreshSession()).rejects.toThrow('Sin conexión');
        expect(stored).toBe('vigente');
    });

    it('revoca la renovación guardada y completa el cierre con un 204', async () => {
        await saveTokens({ accessToken: 'access-1', refreshToken: 'refresh-1' });
        request.mockResolvedValueOnce(new Response(null, { status: 204 }));
        await expect(auth.logout()).resolves.toBeUndefined();
        expect(request).toHaveBeenCalledTimes(1);
        expect(request.mock.calls[0][1]?.method).toBe('POST');
        expect(stored).toBeNull();
        expect(getAccessToken()).toBeNull();
    });

    it('borra localmente antes de revocar el token incluso si falla la red', async () => {
        await saveTokens({ accessToken: 'access-1', refreshToken: 'refresh-1' });
        request.mockImplementationOnce(async () => {
            expect(getAccessToken()).toBeNull();
            expect(stored).toBeNull();
            throw new Error('Sin conexión');
        });
        await expect(auth.logout()).rejects.toThrow('Sin conexión');
        expect(request.mock.calls[0][0]).toMatch(/\/auth\/logout$/);
        expect(JSON.parse(String(request.mock.calls[0][1]?.body)))
            .toEqual({ refresh_token: 'refresh-1' });
    });

    it('permite cerrar cuando ya no hay sesión sin llamar al servidor', async () => {
        await expect(auth.logout()).resolves.toBeUndefined();
        expect(request).not.toHaveBeenCalled();
    });
});

describe('recuperación por correo', () => {
    it('devuelve el mensaje de la solicitud aceptada', async () => {
        request.mockResolvedValueOnce(json({ detail: 'Consulta tu correo.' }, 202));
        await expect(auth.forgotPassword(credentials.email)).resolves.toBe('Consulta tu correo.');
        expect(request.mock.calls[0][0]).toMatch(/\/auth\/password\/forgot$/);
        expect(JSON.parse(String(request.mock.calls[0][1]?.body))).toEqual({ email: credentials.email });
    });

    it('rechaza una respuesta sin mensaje', async () => {
        request.mockResolvedValueOnce(json({ detail: null }, 202));
        await expect(auth.forgotPassword(credentials.email)).rejects.toThrow('Respuesta de recuperación inválida');
    });

    it('envía new_password y acepta el 204 sin cuerpo', async () => {
        request.mockResolvedValueOnce(new Response(null, { status: 204 }));
        const token = 'token-de-enlace-de-prueba';
        await expect(auth.resetPassword({ token, newPassword: ' nueva clave ' }))
            .resolves.toBeUndefined();
        expect(request.mock.calls[0][0]).toMatch(/\/auth\/password\/reset$/);
        expect(JSON.parse(String(request.mock.calls[0][1]?.body)))
            .toEqual({ token, new_password: ' nueva clave ' });
    });
});
