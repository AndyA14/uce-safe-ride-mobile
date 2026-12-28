export const roles = ['STUDENT', 'DRIVER', 'ADMIN', 'SUPPORT'] as const;
export type Role = (typeof roles)[number];

export function isRole(value: unknown): value is Role {
    return roles.some(role => role === value);
}
