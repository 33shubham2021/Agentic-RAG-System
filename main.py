from fastapi import FastAPI
from app.routes.rag_routes import router as rag_router
from app.routes.chat_routes import router as chat_router

app = FastAPI()

app.include_router(rag_router)
app.include_router(chat_router)

