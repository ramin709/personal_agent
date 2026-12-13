from contextlib import asynccontextmanager
from fastapi import FastAPI

from backend.app.router.conversation_router import router as conversation_router
from backend.app.router.execution_router import router as execution_router

from backend.app.database import database


@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()

    yield

    await database.close()


app = FastAPI(lifespan=lifespan)

app.include_router(conversation_router)
app.include_router(execution_router)