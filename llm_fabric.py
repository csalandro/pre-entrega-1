import asyncio
import logging
from collections.abc import AsyncIterator, Callable
from contextlib import aclosing
from typing import TypeVar

import anthropic
import openai

from anthropic_client import AnthropicClient
from config import Settings
from mock_client import MockClient
from openai_client import OpenAIClient
from schemas import ChatMessage, ModelConfig, ModelResponse


logger = logging.getLogger(__name__)
T = TypeVar("T")
ERRORES_TEMPORALES = (
    openai.RateLimitError,
    openai.APIConnectionError,
    anthropic.RateLimitError,
    anthropic.APIConnectionError,
    TimeoutError,
)


class AsyncLLMManager:
    """Selecciona el proveedor y aplica timeout y reintentos compartidos."""

    def __init__(self, settings: Settings | None = None, *, intentos=3, timeout=30):
        if intentos < 1 or timeout <= 0:
            raise ValueError("intentos debe ser >= 1 y timeout debe ser > 0")
        self.settings = settings if settings is not None else Settings()
        self.intentos = intentos
        self.timeout = timeout
        provider = self.settings.llm_provider
        if provider == "mock":
            self.client = MockClient()
        elif provider == "openai":
            if not self.settings.openai_api_key:
                raise ValueError("Falta la variable de entorno OPENAI_API_KEY")
            self.client = OpenAIClient(self.settings)
        elif provider == "anthropic":
            if not self.settings.anthropic_api_key:
                raise ValueError("Falta la variable de entorno ANTHROPIC_API_KEY")
            self.client = AnthropicClient(self.settings)
        else:
            raise ValueError(f"Proveedor LLM desconocido: {provider}")

    async def _with_retries(
        self, operation: Callable[[], AsyncIterator[T]]
    ) -> AsyncIterator[T]:
        for attempt in range(1, self.intentos + 1):
            try:
                async with asyncio.timeout(self.timeout):
                    async with aclosing(operation()) as results:
                        async for result in results:
                            yield result
                return
            except ERRORES_TEMPORALES as error:
                if attempt == self.intentos:
                    raise
                logger.warning(
                    "Error temporal (%s). Intento %s de %s; se reinicia la solicitud.",
                    type(error).__name__, attempt, self.intentos,
                )
                await asyncio.sleep(2 ** attempt)

    async def generate(
        self, messages: list[ChatMessage], params: ModelConfig
    ) -> ModelResponse:
        async def operation():
            yield await self.client.generate(messages, params)

        async with aclosing(self._with_retries(operation)) as results:
            return await anext(results)

    async def stream(
        self, messages: list[ChatMessage], params: ModelConfig
    ) -> AsyncIterator[str]:
        # Cada reintento reinicia la respuesta y puede repetir texto emitido.
        async with aclosing(
            self._with_retries(lambda: self.client.stream(messages, params))
        ) as results:
            async for result in results:
                yield result
