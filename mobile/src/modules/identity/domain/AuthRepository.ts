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