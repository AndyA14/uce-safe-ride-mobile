from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, status

from app.contexts.identity.api.dependencies import IdentityServiceDep, MailerDep, RecoveryServiceDep, SessionServiceDep
from app.contexts.identity.api.schemas import (
    ChangePasswordIn,
    CreateUserIn,
    ForgotPasswordIn,
    LoginIn,
    RefreshIn,
    RegisterIn,
    ResetPasswordIn,
    TokenOut,
    UserOut,
    UserStatusIn,
)
from app.shared.api.dependencies import AdminUser, CurrentUser, StaffReader
from app.shared.domain.roles import Role

auth_router = APIRouter(prefix="/auth", tags=["auth"])
users_router = APIRouter(prefix="/users", tags=["users"])


@auth_router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterIn, service: IdentityServiceDep) -> UserOut:
    """Autorregistro de estudiantes con correo institucional. El rol siempre es STUDENT."""
    user = service.register_student(payload.email, payload.full_name, payload.password)
    return UserOut.from_domain(user)


@auth_router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, service: SessionServiceDep) -> TokenOut:
    """Inicia sesión. Tras 5 contraseñas incorrectas seguidas el correo queda bloqueado 15 min (429)."""
    return TokenOut.from_session(service.login(payload.email, payload.password))


@auth_router.post("/refresh", response_model=TokenOut)
def refresh_session(payload: RefreshIn, service: SessionServiceDep) -> TokenOut:
    """Renueva la sesión: entrega tokens nuevos y el de renovación usado deja de servir.

    Si un token ya canjeado se vuelve a usar, se corta toda esa sesión (posible robo).
    """
    return TokenOut.from_session(service.refresh(payload.refresh_token))


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(payload: RefreshIn, service: SessionServiceDep) -> None:
    """Cierra la sesión de este teléfono (siempre 204, aunque el token ya no sirva)."""
    service.logout(payload.refresh_token)


@auth_router.get("/me", response_model=UserOut)
def me(user: CurrentUser, service: IdentityServiceDep) -> UserOut:
    return UserOut.from_domain(service.get(user.user_id))


@auth_router.post("/me/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(payload: ChangePasswordIn, user: CurrentUser, service: IdentityServiceDep):
    service.change_password(user.user_id, payload.current_password, payload.new_password)


@auth_router.post("/password/forgot", status_code=status.HTTP_202_ACCEPTED)
def forgot_password(
    payload: ForgotPasswordIn, service: RecoveryServiceDep, mailer: MailerDep, background: BackgroundTasks
) -> dict[str, str]:
    """Pide el enlace para recuperar la contraseña ("Enviar enlace").

    Responde siempre 202 con el mismo mensaje, exista o no la cuenta, para no revelar qué
    correos están registrados. El correo se envía en segundo plano, después de responder.
    """
    mail = service.request_reset(payload.email)
    if mail is not None:
        background.add_task(mailer.send, mail)
    return {"detail": "Si el correo está registrado, te enviamos un enlace que vence en 15 minutos."}


@auth_router.post("/password/reset", status_code=status.HTTP_204_NO_CONTENT)
def reset_password(payload: ResetPasswordIn, service: RecoveryServiceDep) -> None:
    """Elige una contraseña nueva con el token del enlace. 422 si el enlace no sirve o venció."""
    service.reset_password(payload.token, payload.new_password)


@users_router.get("", response_model=list[UserOut])
def list_users(_: StaffReader, service: IdentityServiceDep, role: Role | None = None):
    return [UserOut.from_domain(u) for u in service.list(role)]


@users_router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(payload: CreateUserIn, _: AdminUser, service: IdentityServiceDep) -> UserOut:
    """Un administrador crea cuentas de conductores u otros administradores."""
    user = service.create_user(payload.email, payload.full_name, payload.password, payload.role)
    return UserOut.from_domain(user)


@users_router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: UUID, _: StaffReader, service: IdentityServiceDep) -> UserOut:
    return UserOut.from_domain(service.get(user_id))


@users_router.patch("/{user_id}/status", response_model=UserOut)
def set_user_status(user_id: UUID, payload: UserStatusIn, _: AdminUser, service: IdentityServiceDep) -> UserOut:
    return UserOut.from_domain(service.set_active(user_id, payload.is_active))
