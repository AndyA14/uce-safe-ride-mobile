from uuid import UUID

from fastapi import APIRouter, status

from app.contexts.identity.api.dependencies import IdentityServiceDep
from app.contexts.identity.api.schemas import (
    ChangePasswordIn,
    CreateUserIn,
    LoginIn,
    RegisterIn,
    TokenOut,
    UserOut,
    UserStatusIn,
)
from app.shared.api.dependencies import AdminUser, CurrentUser
from app.shared.domain.roles import Role

auth_router = APIRouter(prefix="/auth", tags=["auth"])
users_router = APIRouter(prefix="/users", tags=["users"])


@auth_router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterIn, service: IdentityServiceDep) -> UserOut:
    """Autorregistro de estudiantes con correo institucional. El rol siempre es STUDENT."""
    user = service.register_student(payload.email, payload.full_name, payload.password)
    return UserOut.from_domain(user)


@auth_router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, service: IdentityServiceDep) -> TokenOut:
    result = service.login(payload.email, payload.password)
    return TokenOut(
        access_token=result.token,
        expires_in=result.expires_in,
        user=UserOut.from_domain(result.user),
    )


@auth_router.get("/me", response_model=UserOut)
def me(user: CurrentUser, service: IdentityServiceDep) -> UserOut:
    return UserOut.from_domain(service.get(user.user_id))


@auth_router.post("/me/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(payload: ChangePasswordIn, user: CurrentUser, service: IdentityServiceDep):
    service.change_password(user.user_id, payload.current_password, payload.new_password)


@users_router.get("", response_model=list[UserOut])
def list_users(_: AdminUser, service: IdentityServiceDep, role: Role | None = None):
    return [UserOut.from_domain(u) for u in service.list(role)]


@users_router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(payload: CreateUserIn, _: AdminUser, service: IdentityServiceDep) -> UserOut:
    """Un administrador crea cuentas de conductores u otros administradores."""
    user = service.create_user(payload.email, payload.full_name, payload.password, payload.role)
    return UserOut.from_domain(user)


@users_router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: UUID, _: AdminUser, service: IdentityServiceDep) -> UserOut:
    return UserOut.from_domain(service.get(user_id))


@users_router.patch("/{user_id}/status", response_model=UserOut)
def set_user_status(user_id: UUID, payload: UserStatusIn, _: AdminUser, service: IdentityServiceDep) -> UserOut:
    return UserOut.from_domain(service.set_active(user_id, payload.is_active))
