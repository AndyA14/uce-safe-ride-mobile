import { createAuth } from '@modules/identity/application/auth';
import type { AuthRepository } from '@modules/identity/domain/AuthRepository';
import type { Session } from '@modules/identity/domain/Session';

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

describe('refreshSession', () => {
    it('devuelve la sesión renovada', async () => {
        const session: Session = {
            user: {
                id: 'user-001',
                email: 'estudiante@uce.edu.ec',
                fullName: 'Ana Ruiz',
                role: 'STUDENT',
                isActive: true,
                createdAt: '2026-12-20T10:00:00Z',
            },
        };

        repository.refreshSession.mockResolvedValueOnce(session);

        await expect(auth.refreshSession()).resolves.toEqual(session);

        expect(repository.refreshSession).toHaveBeenCalledTimes(1);
    });

    it('propaga el error cuando la sesión ha expirado', async () => {
        const error = new Error('Sesión expirada');

        repository.refreshSession.mockRejectedValueOnce(error);

        await expect(auth.refreshSession()).rejects.toBe(error);
    });
});

describe('logout', () => {
    it('solicita el cierre de sesión correctamente', async () => {
        repository.logout.mockResolvedValueOnce(undefined);

        await expect(auth.logout()).resolves.toBeUndefined();

        expect(repository.logout).toHaveBeenCalledTimes(1);
    });

    it('propaga los errores al cerrar sesión', async () => {
        const error = new Error('Error al cerrar sesión');

        repository.logout.mockRejectedValueOnce(error);

        await expect(auth.logout()).rejects.toBe(error);
    });
});

describe('forgotPassword', () => {
    it('normaliza el correo y devuelve el mensaje del servidor', async () => {
        const message = 'Consulta tu correo electrónico.';

        repository.forgotPassword.mockResolvedValueOnce(message);

        await expect(
            auth.forgotPassword('  estudiante@uce.edu.ec  ')
        ).resolves.toBe(message);

        expect(repository.forgotPassword).toHaveBeenCalledWith(
            'estudiante@uce.edu.ec'
        );
    });

    it('propaga los errores de recuperación', async () => {
        const error = new Error('Error de recuperación');

        repository.forgotPassword.mockRejectedValueOnce(error);

        await expect(
            auth.forgotPassword('estudiante@uce.edu.ec')
        ).rejects.toBe(error);
    });
});

describe('resetPassword', () => {
    it('envía el token y conserva la nueva contraseña', async () => {
        const input = {
            token: 'token-de-recuperacion-de-prueba',
            newPassword: '  nuevaClave123  ',
        };

        repository.resetPassword.mockResolvedValueOnce(undefined);

        await expect(
            auth.resetPassword(input)
        ).resolves.toBeUndefined();

        expect(repository.resetPassword).toHaveBeenCalledWith({
            token: 'token-de-recuperacion-de-prueba',
            newPassword: '  nuevaClave123  ',
        });
    });

    it('propaga el error cuando el enlace es inválido', async () => {
        const error = new Error('Enlace inválido o expirado');

        repository.resetPassword.mockRejectedValueOnce(error);

        await expect(auth.resetPassword({
            token: 'token-de-recuperacion-invalido',
            newPassword: 'nuevaClave123',
        })).rejects.toBe(error);
    });
});