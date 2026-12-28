import type {
    AuthRepository,
    Credentials,
    PasswordReset,
    Registration,
} from '../domain/AuthRepository';

export function createAuth(repository: AuthRepository) {
    return {
        login({ email, password }: Credentials) {
            return repository.login({
                email: email.trim(),
                password,
            });
        },

        register({ email, fullName, password }: Registration) {
            return repository.register({
                email: email.trim(),
                fullName: fullName.trim(),
                password,
            });
        },

        refreshSession() {
            return repository.refreshSession();
        },

        logout() {
            return repository.logout();
        },

        forgotPassword(email: string) {
            return repository.forgotPassword(email.trim());
        },

        resetPassword(input: PasswordReset) {
            return repository.resetPassword(input);
        },
    };
}