import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlmodel import select

from app.api.dependecies import SessionDep
from app.core.config import settings
from app.models.auth import RefreshToken
from app.models.user import User
from app.repositories.user_repository import get_user_by_id


def create_refresh_token(*, session: SessionDep, user_id: uuid.UUID) -> str:
    refresh_token: str = secrets.token_urlsafe(32)
    expires_at: datetime = datetime.now(timezone.utc) + timedelta(
        minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES
    )
    refresh_token_obj = RefreshToken(token=refresh_token, user_id=user_id, expires_at=expires_at)

    session.add(refresh_token_obj)
    session.commit()
    session.refresh(refresh_token_obj)
    return refresh_token


def get_by_token(*, session: SessionDep, token: str) -> RefreshToken | None:
    return session.exec(select(RefreshToken).where(RefreshToken.token == token)).first()


def revoke(*, session: SessionDep, token: str) -> bool:
    refresh_token: RefreshToken | None = get_by_token(session=session, token=token)
    if not refresh_token:
        return False

    refresh_token.is_revoked = True
    session.add(refresh_token)
    session.commit()

    return True


def revoke_all_for_user(*, session: SessionDep, user_id: uuid.UUID) -> bool:
    user: User | None = get_user_by_id(session=session, user_id=user_id)
    if not user:
        return False
    for token in user.refresh_tokens:
        token.is_revoked = True
        session.add(token)
    session.commit()
    return True


def delete_expired(*, session: SessionDep) -> int:
    expired_tokens = session.exec(
        select(RefreshToken).where(
            RefreshToken.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc)
        )
    ).all()

    count = len(expired_tokens)
    for token in expired_tokens:
        session.delete(token)

    session.commit()
    return count
