from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from schemas import ChatMessage, ModelConfig, ModelResponse

class BaseLLMClient(ABC):
    @abstractmethod
    async def generate(
        self,
        messages: list[ChatMessage],
        params: ModelConfig,
    ) -> ModelResponse:
        """Genera una respuesta desde el LLM."""
        pass

    @abstractmethod
    def stream(
        self,
        messages: list[ChatMessage],
        params: ModelConfig,
    ) -> AsyncIterator[str]:
        """Hace Stream de una respuesta LLM (en pedacitos)."""
        pass