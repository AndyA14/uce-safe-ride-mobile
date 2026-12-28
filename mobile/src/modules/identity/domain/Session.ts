import type { User } from './User';

export type Session = Readonly<{
    user: User;
}>;
