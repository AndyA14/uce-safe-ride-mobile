from dataclasses import dataclass
from datetime import timedelta
from uuid import UUID

import jwt

from app.shared.domain.errors import AuthenticationFailed
from app.shared.domain.roles import Role
from app.shared.domain.time import utc_now


@dataclass(frozen=True)
class TokenClaims:
    user_id: UUID
    role: Role
    email: str


class JwtTokenService:
    def __init__(self, secret: str, algorithm: str, expire_minutes: int, issuer: str) -> None:
        self._secret = secret
        self._algorithm = algorithm
        self._expire = timedelta(minutes=expire_minutes)
        self._issuer = issuer

    @property
    def expires_in_seconds(self) -> int:
        return int(self._expire.total_seconds())

    def issue(self, user_id: UUID, role: Role, email: str) -> str:
        now = utc_now()
        payload = {
            "sub": str(user_id),
            "role": role.value,
            "email": email,
            "iat": now,
            "exp": now + self._expire,
            "iss": self._issuer,
        }
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def decode(self, token: str) -> TokenClaims:
        try:
            payload = jwt.decode(token, self._secret, algorithms=[self._algorithm], issuer=self._issuer)
            return TokenClaims(user_id=UUID(payload["sub"]), role=Role(payload["role"]), email=payload["email"])
        except (jwt.PyJWTError, KeyError, ValueError) as exc:
            raise AuthenticationFailed("Token inválido o expirado") from exc
