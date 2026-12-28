import type { Session } from './Session';
import type { User } from './User';

export type Credentials = Readonly<{
    email: string;
    password: string;
}>;

export type Registration = Credentials & Readonly<{
    fullName: string;
}>;

export type PasswordReset = Readonly<{
    token: string;
    newPassword: string;
}>;

export interface AuthRepository {
    login(input: Credentials): Promise<Session>;
    register(input: Registration): Promise<User>;
    refreshSession(): Promise<Session>;
    logout(): Promise<void>;
    forgotPassword(email: string): Promise<string>;
    resetPassword(input: PasswordReset): Promise<void>;
}
