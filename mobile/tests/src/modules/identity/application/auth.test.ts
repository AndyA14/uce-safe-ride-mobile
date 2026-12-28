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

describe('register', () => {
    it('normaliza el correo y nombre conservando la contraseña', async () => {
        await auth.register({
            email: '  estudiante@uce.edu.ec  ',
            fullName: '  Ana Ruiz  ',
            password: '  ejemplo123  ',
        });

        expect(repository.register).toHaveBeenCalledWith({
            email: 'estudiante@uce.edu.ec',
            fullName: 'Ana Ruiz',
            password: '  ejemplo123  ',
        });
    });

    it('envía únicamente los campos permitidos del registro', async () => {
        const input = {
            email: 'estudiante@uce.edu.ec',
            fullName: 'Ana Ruiz',
            password: 'ejemplo123',
            role: 'ADMIN',
        };

        await auth.register(input);

        expect(repository.register).toHaveBeenCalledWith({
            email: 'estudiante@uce.edu.ec',
            fullName: 'Ana Ruiz',
            password: 'ejemplo123',
        });
    });

    it('no inicia sesión automáticamente después del registro', async () => {
        await auth.register({
            email: 'estudiante@uce.edu.ec',
            fullName: 'Ana Ruiz',
            password: 'ejemplo123',
        });

        expect(repository.register).toHaveBeenCalledTimes(1);
        expect(repository.login).not.toHaveBeenCalled();
    });
});