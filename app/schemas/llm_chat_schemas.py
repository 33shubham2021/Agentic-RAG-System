from pydantic import BaseModel

class LLMChatRequest(BaseModel):
    prompt: str
    name: str