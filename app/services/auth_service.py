import uuid
from datetime import datetime, timezone

from app.api.dependecies import SessionDep
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User, UserCreate
from app.repositories.auth_repository import (
    create_refresh_token,
    get_by_token,
    revoke,
    revoke_all_for_user,
)
from app.repositories.user_repository import create_user, get_user_by_email
from app.services.exceptions import (
    InvalidCredentialsError,
    TokenExpiredError,
    TokenNotFoundError,
    TokenRevokedError,
    UserAlreadyExistsError,
    UserNotFoundError,
)


def reg_user(*, session: SessionDep, user_in: UserCreate, admin: bool = False) -> User:
    existing = get_user_by_email(session=session, email=user_in.email)
    if existing:
        raise UserAlreadyExistsError("Пользователь с такой электронной почтой уже существует")
    update_dict = {"hashed_password": get_password_hash(password=user_in.password)}
    if admin:
        update_dict["role"] = "admin"
    user_obj = User.model_validate(user_in, update=update_dict)

    return create_user(session=session, user=user_obj)


def authenticate(*, session: SessionDep, email: str, password: str) -> User:
    user = get_user_by_email(session=session, email=email)
    if not user:
        raise UserNotFoundError("Пользователь с указанным email не найден")
    if not verify_password(plain_password=password, hashed_password=user.hashed_password):
        raise InvalidCredentialsError("Неверный email или пароль")
    return user


def create_tokens(*, session: SessionDep, user_id: uuid.UUID) -> tuple[str, str]:
    revoke_all_for_user(session=session, user_id=user_id)

    access_token = create_access_token(user_id=str(user_id))
    refresh_token = create_refresh_token(session=session, user_id=user_id)
    return access_token, refresh_token


def refresh_tokens(*, session: SessionDep, token: str) -> tuple[str, str]:
    db_token = get_by_token(session=session, token=token)
    if not db_token:
        raise TokenNotFoundError("Такого токена не существует")
    if db_token.is_revoked:
        raise TokenRevokedError("Токен уже был отозван")
    if db_token.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise TokenExpiredError("Токен истёк")

    new_access_token, new_refresh_token = create_tokens(session=session, user_id=db_token.user_id)
    return new_access_token, new_refresh_token


def logout(*, session: SessionDep, token: str) -> bool:
    return revoke(session=session, token=token)
