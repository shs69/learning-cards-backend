import uuid

from sqlmodel import select

from app.api.dependecies import SessionDep
from app.core.security import get_password_hash
from app.models.user import User, UserCreate


def get_user_by_email(*, session: SessionDep, email: str) -> User | None:
    return session.exec(select(User).where(User.email == email)).first()


def get_user_by_id(*, session: SessionDep, user_id: uuid.UUID) -> User | None:
    return session.exec(select(User).where(User.id == user_id)).first()


def create_user(*, session: SessionDep, user: User) -> User:
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
