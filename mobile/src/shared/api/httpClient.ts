import { env } from '@shared/config/env';
import { ApiError } from './ApiError';
import { withSession } from './sessionManager';

type RequestOptions = {
    method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
    body?: unknown;
    accessToken?: string;
};

async function sendRequest(
    path: `/${string}`,
    options: RequestOptions = {},
): Promise<unknown> {
    const { method = 'GET', body, accessToken } = options;

    const headers: Record<string, string> = {
        Accept: 'application/json',
    };

    if (body !== undefined) {
        headers['Content-Type'] = 'application/json';
    }

    if (accessToken) {
        headers.Authorization = `Bearer ${accessToken}`;
    }

    const response = await fetch(
        `${env.apiBaseUrl}${path}`,
        {
            method,
            headers,
            body: JSON.stringify(body),
        },
    );

    if (response.status === 204) {
        return undefined;
    }

    if (!response.ok) {
        const data: unknown = await response
            .json()
            .catch(() => null);

        const error = ApiError.fromResponse(
            response.status,
            data,
        );

        if (response.status === 429) {
            const seconds = response.headers.get('Retry-After');

            if (seconds && /^\d+$/.test(seconds)) {
                error.retryAfterSeconds = Number(seconds);
            }
        }

        throw error;
    }

    return response.json();
}

// El canje se envía sin token de acceso y nunca se reintenta a sí mismo.
export function exchangeRefreshToken(refreshToken: string): Promise<unknown> {
    return sendRequest('/auth/refresh', {
        method: 'POST',
        body: { refresh_token: refreshToken },
    });
}

type ClientOptions =
    | (RequestOptions & { auth?: false })
    | (Omit<RequestOptions, 'accessToken'> & { auth: true; accessToken?: never });

// Usa { auth: true } para rutas protegidas. Login y registro son públicos.
export async function httpClient(
    path: `/${string}`,
    options: ClientOptions = {},
): Promise<unknown> {
    if (!options.auth) return sendRequest(path, options);

    return withSession(
        accessToken => sendRequest(path, { ...options, accessToken }),
        exchangeRefreshToken,
    );
}
