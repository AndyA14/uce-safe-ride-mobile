export type Credentials = Readonly<{
    email: string;
    password: string;
}>;

export type Registration = Credentials & Readonly<{
    fullName: string;
}>;
