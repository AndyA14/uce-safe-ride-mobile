from uuid import UUID

from sqlalchemy.orm import Session

from app.contexts.identity.infrastructure.repository import SqlAlchemyUserRepository


def is_account_active(session: Session, user_id: UUID) -> bool:
    """Indica si la cuenta existe y sigue activa. Se usa al validar cada token."""
    user = SqlAlchemyUserRepository(session).get(user_id)
    return user is not None and user.is_active
