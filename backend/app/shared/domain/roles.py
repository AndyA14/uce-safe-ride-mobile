from enum import StrEnum


class Role(StrEnum):
    """Roles del sistema (kernel compartido entre contextos)."""

    ADMIN = "ADMIN"
    STUDENT = "STUDENT"
    DRIVER = "DRIVER"
    # Soporte: personal de la central que consulta todo pero no modifica nada (solo lectura).
    SUPPORT = "SUPPORT"
