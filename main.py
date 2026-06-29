from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.routes.rag_routes import router as rag_router
from app.routes.chat_routes import router as chat_router
from app.dto.chroma_db import init_chroma


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_chroma()
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(rag_router)
app.include_router(chat_router)
