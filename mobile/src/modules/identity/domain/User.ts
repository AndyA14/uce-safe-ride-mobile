import type { Role } from './Role';

export type User = Readonly<{
    id: string;
    email: string;
    fullName: string;
    role: Role;
    isActive: boolean;
    createdAt: string;
}>;
