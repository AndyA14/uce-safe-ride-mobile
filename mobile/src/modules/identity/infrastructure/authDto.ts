import { isRole, type Role } from '../domain/Role';
import type { User } from '../domain/User';

// Campos de UserOut que Identity consume del servidor.
type UserDto = {
    id: string;
    email: string;
    full_name: string;
    role: Role;
    is_active: boolean;
    created_at: string;
};

function isRecord(value: unknown): value is Record<string, unknown> {
    return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function isText(value: unknown): value is string {
    return typeof value === 'string' && value.trim().length > 0;
}

function isUserDto(value: unknown): value is UserDto {
    return isRecord(value)
        && isText(value.id)
        && isText(value.email)
        && isText(value.full_name)
        && isRole(value.role)
        && typeof value.is_active === 'boolean'
        && isText(value.created_at);
}

export function toUser(value: unknown): User {
    if (!isUserDto(value)) {
        throw new Error('Respuesta de usuario inválida.');
    }

    return {
        id: value.id,
        email: value.email,
        fullName: value.full_name,
        role: value.role,
        isActive: value.is_active,
        createdAt: value.created_at,
    };
}

export function readLogin(value: unknown) {
    if (!isRecord(value) || !isText(value.access_token) || !isText(value.refresh_token)) {
        throw new Error('Respuesta de inicio de sesión incompleta.');
    }

    return {
        user: toUser(value.user),
        tokens: {
            accessToken: value.access_token,
            refreshToken: value.refresh_token,
        },
    };
}

export function readDetail(value: unknown): string {
    if (!isRecord(value) || !isText(value.detail)) {
        throw new Error('Respuesta de recuperación inválida.');
    }
    return value.detail;
}
