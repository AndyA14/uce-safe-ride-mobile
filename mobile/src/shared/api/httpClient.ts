import { env } from '@shared/config/env';
import { ApiError } from './ApiError';

type RequestOptions = {
    method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
    body?: unknown;
    accessToken?: string;
};

export async function httpClient(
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