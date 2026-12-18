from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.router.conversation_router import router as conversation_router
from backend.app.router.execution_router import router as execution_router

from backend.app.database import database


@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()

    yield

    await database.close()

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app = FastAPI(lifespan=lifespan)

app.include_router(conversation_router)
app.include_router(execution_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)