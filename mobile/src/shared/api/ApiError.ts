export class ApiError extends Error {
    retryAfterSeconds?: number;
    constructor(

        public readonly status: number,
        public readonly code: string,
        message: string,
    ) {
        super(message);
        this.name = 'ApiError';
    }
    static fromResponse(
        status: number,
        body: unknown,
    ): ApiError {
        const data =
            typeof body === 'object' && body !== null
                ? body
                : {};

        const code =
            'error' in data && typeof data.error === 'string'
                ? data.error
                : 'http_error';

        const detail = 'detail' in data
            ? data.detail
            : undefined;

        if (status >= 500) {
            return new ApiError(
                status,
                code,
                'Ocurrió un error en el servidor.',
            );
        }

        if (typeof detail === 'string' && detail.trim()) {
            return new ApiError(status, code, detail);
        }

        if (status === 422 && Array.isArray(detail)) {
            return new ApiError(
                status,
                'validation_error',
                'Revisa los datos ingresados.',
            );
        }

        return new ApiError(
            status,
            code,
            'No se pudo completar la solicitud.',
        );
    }
}
