import bcrypt

from app.shared.domain.errors import InvalidValue

# bcrypt solo acepta hasta 72 bytes; con tildes o "ñ" son menos de 72 caracteres.
MAX_PASSWORD_BYTES = 72


class BcryptPasswordHasher:
    def hash(self, password: str) -> str:
        encoded = password.encode("utf-8")
        if len(encoded) > MAX_PASSWORD_BYTES:
            raise InvalidValue(
                f"La contraseña es demasiado larga (máximo {MAX_PASSWORD_BYTES} bytes; "
                "las letras con tilde o ñ cuentan doble)"
            )
        return bcrypt.hashpw(encoded, bcrypt.gensalt()).decode("utf-8")

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except ValueError:
            return False
