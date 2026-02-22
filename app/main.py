from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

from fastapi import FastAPI
from sqlmodel import Session

from app.api.v1.router import router
from app.core.database import engine, init_db
from app.core.middleware import RateLimitMiddleware, TimingMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, Any]:
    with Session(engine) as session:
        init_db(session)
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(TimingMiddleware)
app.add_middleware(RateLimitMiddleware, max_requests=60, window_seconds=60)

app.include_router(router=router)
