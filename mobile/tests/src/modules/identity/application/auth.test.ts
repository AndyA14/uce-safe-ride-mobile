import { createAuth } from '@modules/identity/application/auth';
import type { AuthRepository } from '@modules/identity/domain/AuthRepository';

const repository: jest.Mocked<AuthRepository> = {
    login: jest.fn(),
    register: jest.fn(),
    refreshSession: jest.fn(),
    logout: jest.fn(),
    forgotPassword: jest.fn(),
    resetPassword: jest.fn(),
};

const auth = createAuth(repository);

beforeEach(() => {
    jest.resetAllMocks();
});

describe('login', () => {
    it('normaliza el correo electrónico', async () => {
        await auth.login({
            email: '  estudiante@uce.edu.ec  ',
            password: 'ejemplo123',
        });

        expect(repository.login).toHaveBeenCalledWith({
            email: 'estudiante@uce.edu.ec',
            password: 'ejemplo123',
        });
    });

    it('conserva los espacios de la contraseña', async () => {
        await auth.login({
            email: 'estudiante@uce.edu.ec',
            password: '  ejemplo123  ',
        });

        expect(repository.login).toHaveBeenCalledWith({
            email: 'estudiante@uce.edu.ec',
            password: '  ejemplo123  ',
        });
    });
});