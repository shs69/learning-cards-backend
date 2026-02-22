from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.cards import router as card_router

router = APIRouter(prefix="/api/v1")

router.include_router(router=auth_router)
router.include_router(router=card_router)
