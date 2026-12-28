import { ApiError } from '@shared/api/ApiError';
import { exchangeRefreshToken, httpClient } from '@shared/api/httpClient';
import { sessionToken } from '@shared/api/sessionManager';
import {
    clearTokens,
    getAccessToken,
    getRefreshToken,
    getSessionId,
    saveTokens,
} from '@shared/api/tokenProvider';

import type {
    AuthRepository,
    Credentials,
    PasswordReset,
    Registration,
} from '../domain/AuthRepository';
import type { Session } from '../domain/Session';
import type { User } from '../domain/User';
import { readDetail, readLogin, toUser } from './authDto';

function ensureSameSession(id: number) {
    if (getSessionId() !== id) {
        throw new ApiError(401, 'session_changed', 'La sesión cambió.');
    }
}

export class HttpAuthRepository implements AuthRepository {
    private loginAttempt = 0;

    async login({ email, password }: Credentials): Promise<Session> {
        const attempt = ++this.loginAttempt;
        const id = getSessionId();
        const response = await httpClient('/auth/login', {
            method: 'POST',
            body: { email, password },
        });

        // Si llegó tarde, este intento ya no puede activar una cuenta.
        ensureSameSession(id);
        if (attempt !== this.loginAttempt) {
            throw new ApiError(401, 'session_changed', 'Se canceló el inicio de sesión.');
        }

        const { user, tokens } = readLogin(response);

        // saveTokens cambia el identificador antes de escribir en SecureStore.
        const saving = saveTokens(tokens);
        const newId = getSessionId();
        await saving;
        ensureSameSession(newId);
        return { user };
    }

    async register({ email, fullName, password }: Registration): Promise<User> {
        const response = await httpClient('/auth/register', {
            method: 'POST',
            body: { email, full_name: fullName, password },
        });
        return toUser(response);
    }

    async refreshSession(): Promise<Session> {
        const id = getSessionId();

        // Al pasar el acceso actual pedimos renovarlo.
        // USR-49 comparte el canje en curso.
        const token = await sessionToken(
            exchangeRefreshToken,
            getAccessToken() ?? undefined,
        );

        ensureSameSession(id);

        // Consultamos el perfil sin iniciar otro canje.
        const profile = await httpClient('/auth/me', {
            accessToken: token,
        });

        ensureSameSession(id);
        return { user: toUser(profile) };
    }

    async logout(): Promise<void> {
        this.loginAttempt++;
        const id = getSessionId();
        let refreshToken: string | null;

        try {
            refreshToken = await getRefreshToken();
            ensureSameSession(id);
        } finally {
            // Cerrar localmente incluso si falla la lectura,
            // sin borrar otra cuenta.
            if (getSessionId() === id) await clearTokens();
        }

        if (refreshToken) {
            await httpClient('/auth/logout', {
                method: 'POST',
                body: { refresh_token: refreshToken },
            });
        }
    }

    async forgotPassword(email: string): Promise<string> {
        const response = await httpClient('/auth/password/forgot', {
            method: 'POST',
            body: { email },
        });
        return readDetail(response);
    }

    async resetPassword({ token, newPassword }: PasswordReset): Promise<void> {
        await httpClient('/auth/password/reset', {
            method: 'POST',
            body: { token, new_password: newPassword },
        });
    }
}
