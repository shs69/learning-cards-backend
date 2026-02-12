import uuid
from datetime import datetime
from typing import Optional, Sequence

from pydantic import EmailStr
from sqlmodel import Field, Relationship, SQLModel


class UserCreate(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=40)
    full_name: str | None = Field(default=None, max_length=255)
