import uuid
from typing import Any

from sqlmodel import Sequence, desc, func, select

from app.api.dependecies import SessionDep
from app.models.cards import Card, CardCreate


def read(session: SessionDep, card_id: uuid.UUID) -> Card | None:
    card = session.get(Card, card_id)
    if not card:
        return None
    return card


def create(session: SessionDep, card_in: Card) -> Card:
    session.add(card_in)
    session.commit()
    session.refresh(card_in)
    return card_in


def update(session: SessionDep, card_id: uuid.UUID, update_dict: dict[Any, Any]) -> Card | None:
    card = session.get(Card, card_id)
    if not card:
        return None

    for key, value in update_dict.items():
        setattr(card, key, value)

    session.commit()
    session.refresh(card)
    return card


def delete(session: SessionDep, card: Card) -> bool:
    session.delete(card)
    session.commit()
    return True
