from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from schemas import ChatMessage, GenerationParams, ModelResponse

class BaseLLMClient(ABC):
    @abstractmethod
    async def generate(
        self,
        messages: list[ChatMessage],
        params: GenerationParams,
    ) -> ModelResponse:
        """Genera una respuesta desde el LLM."""
        pass

    @abstractmethod
    async def stream_generate(
        self,
        messages: list[ChatMessage],
        params: GenerationParams,
    ) -> AsyncIterator[ModelResponse]:
        """Hace Stream de una respuesta LLM (en pedacitos)."""
        pass