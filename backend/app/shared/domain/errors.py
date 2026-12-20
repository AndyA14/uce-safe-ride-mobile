class DomainError(Exception):
    """Error base del dominio. La capa API lo traduce a una respuesta HTTP."""

    code = "domain_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidValue(DomainError):
    code = "invalid_value"


class NotFound(DomainError):
    code = "not_found"


class AlreadyExists(DomainError):
    code = "already_exists"


class ConcurrentWriteConflict(AlreadyExists):
    """La base rechazó el cambio por una restricción única: otra petición simultánea
    guardó antes un dato incompatible. Los servicios lo traducen a un mensaje de su regla."""

    code = "concurrent_write_conflict"


class BusinessRuleViolation(DomainError):
    code = "business_rule_violation"


class PermissionDenied(DomainError):
    code = "permission_denied"


class AuthenticationFailed(DomainError):
    code = "authentication_failed"


class TooManyAttempts(DomainError):
    """Se superó un límite de intentos (por ejemplo, inicios de sesión fallidos)."""

    code = "too_many_attempts"

    def __init__(self, message: str, retry_after_seconds: int) -> None:
        super().__init__(message)
        # Segundos que faltan para poder intentar de nuevo (encabezado Retry-After).
        self.retry_after_seconds = retry_after_seconds
