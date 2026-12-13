from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contexts.identity.domain.model import Email, User
from app.contexts.identity.domain.repository import UserRepository
from app.contexts.identity.infrastructure.orm import UserRecord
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
