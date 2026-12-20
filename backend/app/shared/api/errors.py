from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.shared.domain.errors import (
    AlreadyExists,
    AuthenticationFailed,
    BusinessRuleViolation,
    DomainError,
    InvalidValue,
    NotFound,
    PermissionDenied,
    TooManyAttempts,
)

_STATUS_BY_ERROR: dict[type[DomainError], int] = {
    InvalidValue: status.HTTP_422_UNPROCESSABLE_CONTENT,
    NotFound: status.HTTP_404_NOT_FOUND,
    AlreadyExists: status.HTTP_409_CONFLICT,
    BusinessRuleViolation: status.HTTP_409_CONFLICT,
    PermissionDenied: status.HTTP_403_FORBIDDEN,
    AuthenticationFailed: status.HTTP_401_UNAUTHORIZED,
    TooManyAttempts: status.HTTP_429_TOO_MANY_REQUESTS,
}


def _status_for(error: DomainError) -> int:
    for error_type in type(error).__mro__:
        if error_type in _STATUS_BY_ERROR:
            return _STATUS_BY_ERROR[error_type]
    return status.HTTP_400_BAD_REQUEST


async def _domain_error_handler(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, DomainError)
    headers = {"WWW-Authenticate": "Bearer"} if isinstance(exc, AuthenticationFailed) else None
    if isinstance(exc, TooManyAttempts):
        # Le dice a la app cuántos segundos esperar antes de reintentar.
        headers = {"Retry-After": str(exc.retry_after_seconds)}
    return JSONResponse(
        status_code=_status_for(exc),
        content={"error": exc.code, "detail": exc.message},
        headers=headers,
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, _domain_error_handler)
