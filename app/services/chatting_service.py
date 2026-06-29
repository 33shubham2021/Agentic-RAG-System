from abc import ABC, abstractmethod


class ChattingService(ABC):

    @abstractmethod
    def chat(self, message: str, conversation_history: list[dict] | None = None) -> str:
        """Send a message to the LLM in simple chat mode."""
        ...

    @abstractmethod
    def invoke(self, message: str, context: str, conversation_history: list[dict] | None = None) -> str:
        """Send a message to the LLM with retrieved RAG context."""
        ...
