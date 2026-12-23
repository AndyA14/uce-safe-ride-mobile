import { httpClient } from '@shared/api/httpClient';

jest.mock('@shared/config/env', () => ({
    env: {
        apiBaseUrl: 'https://api.example.org/api/v1',
    },
}));

afterEach(() => {
    jest.restoreAllMocks();
});

it('consulta rutas con el token de acceso', async () => {
    const request = jest.spyOn(globalThis, 'fetch')
        .mockResolvedValue(
            new Response('[{"id":1}]'),
        );

    const result = await httpClient('/routes', {
        accessToken: 'demo',
    });

    expect(request).toHaveBeenCalledWith(
        'https://api.example.org/api/v1/routes',
        expect.objectContaining({
            method: 'GET',
            headers: expect.objectContaining({
                Authorization: 'Bearer demo',
            }),
        }),
    );

    expect(result).toEqual([{ id: 1 }]);
});

it('envía el login como JSON sin token', async () => {
    const request = jest.spyOn(globalThis, 'fetch')
        .mockResolvedValue(
            new Response('{}'),
        );

    const body = {
        email: 'demo@example.org',
        password: 'ejemplo',
    };

    await httpClient('/auth/login', {
        method: 'POST',
        body,
    });

    expect(request).toHaveBeenCalledWith(
        'https://api.example.org/api/v1/auth/login',
        {
            method: 'POST',
            headers: {
                Accept: 'application/json',
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(body),
        },
    );
});

it('acepta el cierre de sesión sin contenido', async () => {
    jest.spyOn(globalThis, 'fetch').mockResolvedValue(
        new Response(null, { status: 204 }),
    );

    await expect(
        httpClient('/auth/logout', { method: 'POST' }),
    ).resolves.toBeUndefined();
});

it('convierte un conflicto de reserva en ApiError', async () => {
    const data = {
        error: 'business_rule_violation',
        detail: 'El bus está lleno',
    };

    jest.spyOn(globalThis, 'fetch').mockResolvedValue(
        new Response(JSON.stringify(data), {
            status: 409,
        }),
    );

    await expect(
        httpClient('/trips/1/reservations', {
            method: 'POST',
        }),
    ).rejects.toMatchObject({
        name: 'ApiError',
        status: 409,
        code: data.error,
        message: data.detail,
    });
});

it('conserva los segundos de espera del 429', async () => {
    jest.spyOn(globalThis, 'fetch').mockResolvedValue(
        new Response('{"error":"too_many_attempts"}', {
            status: 429,
            headers: {
                'Retry-After': '30',
            },
        }),
    );

    await expect(
        httpClient('/auth/login', { method: 'POST' }),
    ).rejects.toMatchObject({
        status: 429,
        retryAfterSeconds: 30,
    });
});

it('conserva el estado HTTP si el servidor devuelve HTML', async () => {
    jest.spyOn(globalThis, 'fetch').mockResolvedValue(
        new Response('<h1>Error</h1>', {
            status: 502,
        }),
    );

    await expect(
        httpClient('/routes'),
    ).rejects.toMatchObject({
        name: 'ApiError',
        status: 502,
    });
});