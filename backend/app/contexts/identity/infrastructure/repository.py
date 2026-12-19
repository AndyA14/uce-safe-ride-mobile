from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.contexts.identity.domain.model import Email, PasswordReset, User
from app.contexts.identity.domain.repository import PasswordResetRepository, UserRepository
from app.contexts.identity.infrastructure.orm import PasswordResetRecord, UserRecord
from app.shared.domain.roles import Role
from app.shared.domain.time import as_utc


def _to_domain(record: UserRecord) -> User:
    return User(
        id=record.id,
        email=Email(record.email),
        full_name=record.full_name,
        password_hash=record.password_hash,
        role=Role(record.role),
        is_active=record.is_active,
        created_at=as_utc(record.created_at),
    )


def _apply(user: User, record: UserRecord) -> None:
    record.email = user.email.value
    record.full_name = user.full_name
    record.password_hash = user.password_hash
    record.role = user.role.value
    record.is_active = user.is_active
    record.created_at = user.created_at


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: User) -> None:
        record = UserRecord(id=user.id)
        _apply(user, record)
        self._session.add(record)

    def save(self, user: User) -> None:
        record = self._session.get(UserRecord, user.id)
        if record is None:
            self.add(user)
            return
        _apply(user, record)

    def get(self, user_id: UUID) -> User | None:
        record = self._session.get(UserRecord, user_id)
        return _to_domain(record) if record else None

    def get_by_email(self, email: Email) -> User | None:
        record = self._session.scalar(select(UserRecord).where(UserRecord.email == email.value))
        return _to_domain(record) if record else None

    def list(self, role: Role | None = None) -> list[User]:
        query = select(UserRecord).order_by(UserRecord.created_at)
        if role is not None:
            query = query.where(UserRecord.role == role.value)
        return [_to_domain(r) for r in self._session.scalars(query)]

    def exists_with_role(self, role: Role) -> bool:
        query = select(UserRecord.id).where(UserRecord.role == role.value).limit(1)
        return self._session.scalar(query) is not None


def _reset_to_domain(r: PasswordResetRecord) -> PasswordReset:
    """Convierte una fila de la tabla en el objeto de dominio PasswordReset."""
    return PasswordReset(
        id=r.id,
        user_id=r.user_id,
        token_hash=r.token_hash,
        created_at=as_utc(r.created_at),
        expires_at=as_utc(r.expires_at),
        used_at=as_utc(r.used_at) if r.used_at else None,
        revoked_at=as_utc(r.revoked_at) if r.revoked_at else None,
    )


class SqlAlchemyPasswordResetRepository(PasswordResetRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, reset: PasswordReset) -> None:
        self._session.add(
            PasswordResetRecord(
                id=reset.id,
                user_id=reset.user_id,
                token_hash=reset.token_hash,
                created_at=reset.created_at,
                expires_at=reset.expires_at,
                used_at=reset.used_at,
                revoked_at=reset.revoked_at,
            )
        )

    def save(self, reset: PasswordReset) -> None:
        record = self._session.get(PasswordResetRecord, reset.id)
        if record is None:
            self.add(reset)
            return
        # Lo único que cambia después de crearlo es si se usó o se anuló.
        record.used_at = reset.used_at
        record.revoked_at = reset.revoked_at

    def by_token_hash(self, token_hash: str, for_update: bool = False) -> PasswordReset | None:
        query = select(PasswordResetRecord).where(PasswordResetRecord.token_hash == token_hash)
        if for_update:
            # Bloqueo de fila en PostgreSQL: el mismo enlace no se usa dos veces a la vez.
            query = query.with_for_update()
        record = self._session.scalar(query)
        return _reset_to_domain(record) if record else None

    def open_of(self, user_id: UUID) -> list[PasswordReset]:
        rows = self._session.scalars(
            select(PasswordResetRecord).where(
                PasswordResetRecord.user_id == user_id,
                PasswordResetRecord.used_at.is_(None),
                PasswordResetRecord.revoked_at.is_(None),
            )
        )
        return [_reset_to_domain(r) for r in rows]

    def count_since(self, user_id: UUID, since: datetime) -> int:
        return self._session.scalar(
            select(func.count())
            .select_from(PasswordResetRecord)
            .where(PasswordResetRecord.user_id == user_id, PasswordResetRecord.created_at >= since)
        )
