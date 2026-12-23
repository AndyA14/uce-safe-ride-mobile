import { ApiError } from '@shared/api/ApiError';

describe('ApiError', () => {
    it('conserva la información del error HTTP', () => {
        const error = new ApiError(
            409,
            'business_rule_violation',
            'Ya tienes una reserva activa',
        );

        expect(error.status).toBe(409);
        expect(error.code).toBe('business_rule_violation');
        expect(error.message).toBe('Ya tienes una reserva activa');
    });

    it('es una instancia de Error', () => {
        const error = new ApiError(
            404,
            'not_found',
            'Recurso no encontrado',
        );

        expect(error).toBeInstanceOf(Error);
        expect(error).toBeInstanceOf(ApiError);
    });
    describe('ApiError.fromResponse', () => {
        it.each([
            [401, 'authentication_failed', 'Credenciales incorrectas'],
            [403, 'permission_denied', 'Permiso denegado'],
            [404, 'not_found', 'Viaje no encontrado'],
            [409, 'business_rule_violation', 'Ya tienes una reserva activa'],
            [409, 'already_exists', 'El recurso ya existe'],
            [409, 'concurrent_write_conflict', 'Conflicto de concurrencia'],
            [422, 'invalid_value', 'Correo electrónico inválido'],
            [429, 'too_many_attempts', 'Demasiados intentos'],
        ] as const)(
            'interpreta HTTP %i con código %s',
            (status, code, message) => {
                const error = ApiError.fromResponse(status, {
                    error: code,
                    detail: message,
                });

                expect(error.status).toBe(status);
                expect(error.code).toBe(code);
                expect(error.message).toBe(message);
            },
        );
        });

        it('interpreta los errores de validación', () => {
            const error = ApiError.fromResponse(422, {
                detail: [
                    {
                        loc: ['body', 'password'],
                        msg: 'String too short',
                        type: 'string_too_short',
                    },
                ],
            });

            expect(error.code).toBe('validation_error');
            expect(error.message).toBe(
                'Revisa los datos ingresados.',
            );
        });

        it('maneja una respuesta vacía', () => {
            const error = ApiError.fromResponse(404, null);

            expect(error.status).toBe(404);
            expect(error.code).toBe('http_error');
            expect(error.message).toBe(
                'No se pudo completar la solicitud.',
            );
        });

        it('maneja propiedades de tipos inesperados', () => {
            const error = ApiError.fromResponse(400, {
                error: 123,
                detail: 456,
            });

            expect(error.code).toBe('http_error');
            expect(error.message).toBe(
                'No se pudo completar la solicitud.',
            );
        });

        it('devuelve un mensaje genérico ante errores internos', () => {
            const error = ApiError.fromResponse(500, {
                detail: 'Error interno de base de datos',
            });

            expect(error.message).toBe(
                'Ocurrió un error en el servidor.',
            );
        });

});