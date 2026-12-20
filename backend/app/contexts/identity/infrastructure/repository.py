from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.contexts.identity.domain.access_log import AccessEvent, AccessLogEntry
from app.contexts.identity.domain.model import Email, PasswordReset, User
from app.contexts.identity.domain.repository import (
    AccessLogRepository,
    LoginThrottleRepository,
    PasswordResetRepository,
    RefreshTokenRepository,
    UserRepository,
)
from app.contexts.identity.domain.sessions import LoginThrottle, RefreshToken
from app.contexts.identity.infrastructure.orm import (
    AccessLogRecord,
    LoginThrottleRecord,
    PasswordResetRecord,
    RefreshTokenRecord,
    UserRecord,
)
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

    def count_by_role(self) -> dict[Role, int]:
        rows = self._session.execute(
            select(UserRecord.role, func.count(UserRecord.id))
            .where(UserRecord.is_active.is_(True))
            .group_by(UserRecord.role)
        )
        return {Role(role): count for role, count in rows}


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


def _opt(value: datetime | None) -> datetime | None:
    """Fecha opcional en UTC."""
    return as_utc(value) if value else None


class SqlAlchemyLoginThrottleRepository(LoginThrottleRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, email: str) -> LoginThrottle | None:
        r = self._session.get(LoginThrottleRecord, email)
        if r is None:
            return None
        return LoginThrottle(
            email=r.email,
            failed_count=r.failed_count,
            window_started_at=_opt(r.window_started_at),
            locked_until=_opt(r.locked_until),
        )

    def save(self, throttle: LoginThrottle) -> None:
        r = self._session.get(LoginThrottleRecord, throttle.email)
        if r is None:
            r = LoginThrottleRecord(email=throttle.email)
            self._session.add(r)
        r.failed_count = throttle.failed_count
        r.window_started_at = throttle.window_started_at
        r.locked_until = throttle.locked_until


def _refresh(r: RefreshTokenRecord) -> RefreshToken:
    return RefreshToken(
        id=r.id,
        user_id=r.user_id,
        family_id=r.family_id,
        token_hash=r.token_hash,
        created_at=as_utc(r.created_at),
        expires_at=as_utc(r.expires_at),
        used_at=_opt(r.used_at),
        revoked_at=_opt(r.revoked_at),
    )


class SqlAlchemyRefreshTokenRepository(RefreshTokenRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, token: RefreshToken) -> None:
        r = self._session.get(RefreshTokenRecord, token.id)
        if r is None:
            r = RefreshTokenRecord(
                id=token.id,
                user_id=token.user_id,
                family_id=token.family_id,
                token_hash=token.token_hash,
                created_at=token.created_at,
                expires_at=token.expires_at,
            )
            self._session.add(r)
        r.used_at = token.used_at
        r.revoked_at = token.revoked_at

    def by_token_hash(self, token_hash: str, for_update: bool = False) -> RefreshToken | None:
        query = select(RefreshTokenRecord).where(RefreshTokenRecord.token_hash == token_hash)
        if for_update:
            # Dos canjes simultáneos del mismo token: el segundo espera y lo ve ya usado.
            query = query.with_for_update()
        r = self._session.scalars(query).first()
        return _refresh(r) if r else None

    def revoke_family(self, family_id: UUID, now: datetime) -> None:
        self._session.execute(
            update(RefreshTokenRecord)
            .where(RefreshTokenRecord.family_id == family_id, RefreshTokenRecord.revoked_at.is_(None))
            .values(revoked_at=now)
        )

    def revoke_all_of(self, user_id: UUID, now: datetime) -> None:
        self._session.execute(
            update(RefreshTokenRecord)
            .where(RefreshTokenRecord.user_id == user_id, RefreshTokenRecord.revoked_at.is_(None))
            .values(revoked_at=now)
        )


class SqlAlchemyAccessLogRepository(AccessLogRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def append(self, entry: AccessLogEntry) -> None:
        self._session.add(
            AccessLogRecord(
                id=entry.id,
                event=entry.event.value,
                email=entry.email,
                user_id=entry.user_id,
                ip=entry.ip,
                user_agent=entry.user_agent,
                occurred_at=entry.occurred_at,
            )
        )

    def list(
        self,
        *,
        user_id: UUID | None = None,
        email: str | None = None,
        event: AccessEvent | None = None,
        limit: int = 100,
    ) -> list[AccessLogEntry]:
        query = select(AccessLogRecord).order_by(AccessLogRecord.occurred_at.desc()).limit(limit)
        if user_id is not None:
            query = query.where(AccessLogRecord.user_id == user_id)
        if email is not None:
            query = query.where(AccessLogRecord.email == email.strip().lower())
        if event is not None:
            query = query.where(AccessLogRecord.event == event.value)
        return [
            AccessLogEntry(
                id=r.id,
                event=AccessEvent(r.event),
                email=r.email,
                user_id=r.user_id,
                ip=r.ip,
                user_agent=r.user_agent,
                occurred_at=as_utc(r.occurred_at),
            )
            for r in self._session.scalars(query)
        ]
