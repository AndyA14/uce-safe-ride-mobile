from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.contexts.identity.application.sessions import SessionTokens
from app.contexts.identity.domain.model import User
from app.shared.domain.roles import Role

# Límite en caracteres; el límite real de bcrypt (72 bytes) lo valida BcryptPasswordHasher.
Password = Field(min_length=8, max_length=72)


class RegisterIn(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=3, max_length=150)
    password: str = Password


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class ChangePasswordIn(BaseModel):
    current_password: str = Field(min_length=1, max_length=72)
    new_password: str = Password


class ForgotPasswordIn(BaseModel):
    """Correo institucional de la pantalla "Recuperar acceso"."""

    email: EmailStr


class ResetPasswordIn(BaseModel):
    """Contraseña nueva elegida desde el enlace del correo."""

    # Token que trae el enlace (``?token=...``).
    token: str = Field(min_length=20, max_length=200)
    new_password: str = Password


class CreateUserIn(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=3, max_length=150)
    password: str = Password
    # Los estudiantes se registran solos; el administrador crea conductores, administradores y Soporte.
    role: Literal[Role.DRIVER, Role.ADMIN, Role.SUPPORT]


class UserStatusIn(BaseModel):
    is_active: bool


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    full_name: str
    role: Role
    is_active: bool
    created_at: datetime

    @classmethod
    def from_domain(cls, user: User) -> "UserOut":
        return cls(
            id=user.id,
            email=user.email.value,
            full_name=user.full_name,
            role=user.role,
            is_active=user.is_active,
            created_at=user.created_at,
        )


class RefreshIn(BaseModel):
    """Token de renovación que la app guarda de forma segura (Keychain / Keystore)."""

    refresh_token: str = Field(min_length=20, max_length=200)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    # Segundos de vida del token de acceso (15 minutos por defecto).
    expires_in: int
    # Token para renovar la sesión con POST /auth/refresh (sirve una sola vez).
    refresh_token: str
    # Segundos de vida del token de renovación (30 días por defecto).
    refresh_expires_in: int
    user: UserOut

    @classmethod
    def from_session(cls, s: SessionTokens) -> "TokenOut":
        return cls(
            access_token=s.access_token,
            expires_in=s.expires_in,
            refresh_token=s.refresh_token,
            refresh_expires_in=s.refresh_expires_in,
            user=UserOut.from_domain(s.user),
        )
