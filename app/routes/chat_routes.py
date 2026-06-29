from fastapi import APIRouter, HTTPException, status
from app.schemas.llm_chat_schemas import LLMChatRequest
from app.services.gemini_chatting_service import GeminiChattingService
from app.enums.llm_models import LLMModels

from dotenv import load_dotenv
import os

load_dotenv()

router = APIRouter(prefix="/api/v1/chat", tags=["LLM Chat Routes"])

google_api_key = os.getenv("GOOGLE_API_KEY")



@router.post("/gemini-llm")
def chat_with_gemini_llm(body: LLMChatRequest):
    """Endpoint for accessing gemini LLM in chat mode"""

    gemini_service = GeminiChattingService(google_api_key, LLMModels.GEMINI_FLASH)
    response = gemini_service.chat(message=body.prompt)

    return {"name": body.name, "response": response}