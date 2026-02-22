import uuid
from typing import TYPE_CHECKING

from pydantic import EmailStr
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.auth import RefreshToken
    from app.models.cards import Card


class UserBase(SQLModel):
    email: EmailStr = Field(max_length=255, index=True, unique=True)
    full_name: str | None = Field(default=None, max_length=255)
    role: str = Field(default="student")


class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    cards: list["Card"] = Relationship(back_populates="owner", cascade_delete=True)
    refresh_tokens: list["RefreshToken"] = Relationship(back_populates="user", cascade_delete=True)


class UserCreate(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=40)
    full_name: str | None = Field(default=None, max_length=255)


class UserPublic(SQLModel):
    email: EmailStr
    full_name: str | None
    role: str
