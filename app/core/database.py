from sqlmodel import Session, SQLModel, create_engine, select

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.auth import *
from app.models.cards import *
from app.models.user import *

engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))


def init_db(session: Session) -> None:
    SQLModel.metadata.create_all(engine)

    user = session.exec(select(User)).first()
    if not user:
        user_in = UserCreate(
            email="test@mail.ru",
            password="qwerty123",
        )
        user = User(
            email=user_in.email,
            full_name=user_in.full_name,
            hashed_password=get_password_hash(password=user_in.password),
        )
        session.add(user)
        session.commit()
        session.refresh(user)
