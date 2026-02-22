import json
import re
import uuid
from typing import Any

import fitz
import httpx
from fastapi import UploadFile

from app.api.dependecies import SessionDep
from app.models.cards import Card, CardContainerList, CardCreate, CardPublic
from app.models.user import User
from app.repositories.card_repository import create, delete, read, update
from app.repositories.user_repository import get_user_by_id
from app.services import exceptions


def get_all_cards(*, current_user: User) -> CardContainerList:
    sorted_cards = sorted(current_user.cards, key=lambda c: c.created_at, reverse=True)
    cards_public = [CardPublic.model_validate(card) for card in sorted_cards]
    return CardContainerList(cards=cards_public, count=len(cards_public))


def get_card(*, session: SessionDep, current_user_id: uuid.UUID, card_id: uuid.UUID) -> Card:
    card = read(session=session, card_id=card_id)
    if not card:
        raise exceptions.CardNotFound("Карточки с таким id не существует")
    if card.user_id == current_user_id:
        return card
    else:
        raise exceptions.PermissionDenied("Недостаточно прав для просмотра этой карточки")


def create_card(
    *,
    session: SessionDep,
    user_id: uuid.UUID,
    card_in: CardCreate = CardCreate(),
) -> Card:
    card_in.user_id = user_id
    card = Card.model_validate(card_in)
    card_obj = create(session=session, card_in=card)
    return card_obj


def delete_card(*, session: SessionDep, current_user_id: uuid.UUID, card_id: uuid.UUID) -> Card:
    card = read(session=session, card_id=card_id)
    if not card:
        raise exceptions.CardNotFound("Карточки с таким id не существует")
    if card.user_id == current_user_id:
        delete(session=session, card=card)
    else:
        raise exceptions.PermissionDenied("У вас нет прав на удаление этой карточки")
    return card


async def request_to_llm(*, session: SessionDep, card_id: uuid.UUID, text: str) -> Any:
    prompt = f"""Ты — ассистент по созданию учебных карточек. 
        Я дам тебе текст конспекта. Составь из него **массив карточек** в формате JSON:
        [
        {{
            "question": "Вопрос тут",
            "answer": "Ответ тут"
        }},
        ...
        ]

        Правила:
        - Выдавай **только JSON**, никаких лишних слов.
        - Все вопросы и ответы должны быть на русском, лаконичные и точные.
        - Вопросы должны быть короткие и понятные.
        - Каждый объект массива — отдельная карточка.

        Вот текст для карточек:
        "{text}"
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://127.0.0.1:8080/v1/chat/completions",
            json={
                "temperature": 0.7,
                "max_tokens": 2000,
                "messages": [
                    {"role": "system", "content": "Ты выдаёшь только JSON без пояснений."},
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=120.0,
        )
        response.raise_for_status()
        result = clear_llm_response(response.json()["choices"][0]["message"]["content"])
        cards_data = json.loads(result)
        db_data = {}
        for index, elem in enumerate(cards_data, 1):
            db_data[str(index)] = elem
        update(
            session=session,
            card_id=card_id,
            update_dict={"content": db_data, "content_len": len(db_data)},
        )
        return cards_data


def pdf_to_text(upload_file: UploadFile) -> str:
    file_bytes = upload_file.file.read()
    pdf_doc = fitz.open(stream=file_bytes, filetype="pdf")
    text = ""
    for page in pdf_doc:
        page_text = page.get_text("text")
        text += "".join(page_text)
    pdf_doc.close()
    return text.strip()


def clear_llm_response(text: str) -> str:
    text = re.sub(r"^```json\s*|\s*```$", "", text.strip(), flags=re.MULTILINE)
    return text.strip()
