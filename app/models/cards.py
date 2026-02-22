import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, List

from sqlmodel import JSON, Column, Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.user import User


class CardCreate(SQLModel):
    content: dict[str, dict[str, str]] = {}
    title: str = ""
    user_id: uuid.UUID | None = None
    content_len: int = 0


class Card(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str = Field(index=True)
    content: dict[str, dict[str, str]] = Field(sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False, ondelete="CASCADE")
    owner: "User" = Relationship(back_populates="cards")
    content_len: int


class CardPublic(SQLModel):
    id: uuid.UUID
    title: str
    created_at: datetime
    content: dict[str, dict[str, str]] = Field(sa_column=Column(JSON))


class CardContainerList(SQLModel):
    cards: List[CardPublic]
    count: int
