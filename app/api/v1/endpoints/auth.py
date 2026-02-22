from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm

from app.api.dependecies import CurrentUser, SessionDep
from app.core.config import settings
from app.core.security import create_access_token
from app.models.auth import Token
from app.models.user import User, UserCreate, UserPublic
from app.services import auth_service, exceptions

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserPublic,
    summary="Регистрация",
    description="Регистрация нового пользователя",
)
def register(session: SessionDep, user_in: UserCreate) -> User:
    user = auth_service.reg_user(session=session, user_in=user_in)
    return user


@router.get(
    "/login",
    response_model=Token,
    summary="Авторизация через почту и пароль",
    description="Получить JWT access и refresh токены",
    responses={
        200: {"description": "Успешная авторизация"},
        401: {"description": "Неверный email или пароль"},
        404: {"description": "Пользователь с указанным email не найден"},
    },
)
def login_access_token(
    session: SessionDep, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
) -> JSONResponse:
    try:
        user = auth_service.authenticate(
            session=session, email=form_data.username, password=form_data.password
        )
    except exceptions.UserNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except exceptions.InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token, refresh_token = auth_service.create_tokens(session=session, user_id=user.id)
    response = JSONResponse(content=Token(access_token=access_token).model_dump())
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_MINUTES * 60,
        path="/api/v1/auth",
    )
    return response


@router.post(
    "/refresh",
    response_model=Token,
    summary="Обновление токена",
    description="Обновить JWT access и refresh токен",
    responses={
        200: {"description": "Токены успешно обновлены"},
        404: {"description": "Такого токена не существует"},
        403: {"description": "Токен уже был отозван/Токен истёк"},
    },
)
def refresh(session: SessionDep, request: Request) -> JSONResponse:
    refresh_token_str = request.cookies.get("refresh_token")
    print(refresh_token_str)
    if not refresh_token_str:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Refresh токен не найден"
        )
    try:
        new_access_token, new_refresh_token = auth_service.refresh_tokens(
            session=session, token=refresh_token_str
        )
    except exceptions.TokenNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except exceptions.TokenRevokedError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except exceptions.TokenExpiredError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))

    response = JSONResponse(content=Token(access_token=new_access_token).model_dump())
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_MINUTES * 60,
        path="/api/v1/auth",
    )

    return response


@router.delete(
    "/logout", response_model=Token, summary="Выход из профиля", description="Отзыв refresh токена"
)
def logout(session: SessionDep, request: Request, current_user: CurrentUser) -> JSONResponse:
    refresh_token_str = request.cookies.get("refresh_token")
    if refresh_token_str:
        print(auth_service.logout(session=session, token=refresh_token_str))

    response = JSONResponse(content={"message": "Успешный выход из профиля"})
    response.delete_cookie(key="refresh_token", path="/api/v1/auth")
    return response


@router.get("/me", response_model=UserPublic, summary="Тест JWT access токена")
def test_token(current_user: CurrentUser) -> User:
    return current_user
