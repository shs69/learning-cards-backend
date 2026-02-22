import uuid
from typing import Any

from fastapi import APIRouter, BackgroundTasks, HTTPException, UploadFile, status

from app.api.dependecies import CurrentUser, SessionDep
from app.models.cards import Card, CardContainerList, CardPublic
from app.services import card_service, exceptions

router = APIRouter(prefix="/cards", tags=["cards"])


@router.get(
    "/all", summary="Все карточки пользователя", description="Получение всех карточек пользователя"
)
def all_cards(current_user: CurrentUser) -> CardContainerList:
    return card_service.get_all_cards(current_user=current_user)


@router.post(
    "/create",
    summary="Создать карточки",
    description="Создание новых карточек на основе полученного файла",
)
def create_card(
    session: SessionDep,
    current_user: CurrentUser,
    background_tasks: BackgroundTasks,
    file: UploadFile,
) -> Card:
    card = card_service.create_card(session=session, user_id=current_user.id)
    text = card_service.pdf_to_text(file)
    background_tasks.add_task(
        card_service.request_to_llm, text=text, card_id=card.id, session=session
    )
    return card


@router.delete(
    "/{card_id}",
    summary="Удалить карточку",
    description="Удаление карточки пользователя по id",
    response_model=CardPublic,
)
def delete(session: SessionDep, current_user: CurrentUser, card_id: uuid.UUID) -> Card:
    try:
        card = card_service.delete_card(
            session=session, current_user_id=current_user.id, card_id=card_id
        )
    except exceptions.CardNotFound as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except exceptions.PermissionDenied as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    return card


@router.get(
    "/{card_id}",
    summary="Получить карточку по id",
    description="Получение карточки по id",
    response_model=CardPublic,
)
def get_card(session: SessionDep, current_user: CurrentUser, card_id: uuid.UUID) -> Card:
    try:
        card = card_service.get_card(
            session=session, current_user_id=current_user.id, card_id=card_id
        )
    except exceptions.CardNotFound as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except exceptions.PermissionDenied as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    return card
