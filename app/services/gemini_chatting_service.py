from google import genai
from app.services.chatting_service import ChattingService


class GeminiChattingService(ChattingService):

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash"):
        self._client = genai.Client(api_key=api_key)
        self._model = model

    def chat(self, message: str, conversation_history: list[dict] | None = None) -> str:
        contents = self._build_contents(message, conversation_history)
        response = self._client.models.generate_content(
            model=self._model,
            contents=contents,
        )
        return response.text

    def invoke(self, message: str, context: str, conversation_history: list[dict] | None = None) -> str:
        contents = self._build_contents(message, conversation_history)
        response = self._client.models.generate_content(
            model=self._model,
            contents=contents,
            config=genai.types.GenerateContentConfig(
                system_instruction=f"Answer the question using only the context below.\n\n{context}",
            ),
        )
        return response.text

    def _build_contents(self, message: str, history: list[dict] | None) -> list[dict]:
        # history entries: {"role": "user"|"model", "content": "..."}
        contents = []
        if history:
            for turn in history:
                contents.append({"role": turn["role"], "parts": [{"text": turn["content"]}]})
        contents.append({"role": "user", "parts": [{"text": message}]})
        return contents
