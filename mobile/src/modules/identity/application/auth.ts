import type {
    AuthRepository,
    Credentials,
} from '../domain/AuthRepository';

export function createAuth(repository: AuthRepository) {
    return {
        login({ email, password }: Credentials) {
            return repository.login({
                email: email.trim(),
                password,
            });
        },
    };
}