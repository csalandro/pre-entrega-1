import asyncio

import anthropic
import openai

from base import BaseLLMClient
from anthropic_client import AnthropicClient
from openai_client import OpenAIClient
from config import settings
from schemas import ModelResponse

def create_llm_client() -> BaseLLMClient:
    """Crea un cliente LLM según la configuración."""
    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("Falta la variable de entorno OPENAI_API_KEY")
        return OpenAIClient()
    elif settings.llm_provider == "anthropic":
        if not settings.anthropic_api_key:
            raise ValueError("Falta la variable de entorno ANTHROPIC_API_KEY")
        return AnthropicClient()
    else:
        raise ValueError(f"Proveedor LLM desconocido: {settings.llm_provider}")


ERRORES_TEMPORALES = (
    openai.RateLimitError,  # 429: demasiados pedidos
    openai.APIConnectionError,  # problema de red (incluye timeouts del SDK)
    anthropic.RateLimitError,
    anthropic.APIConnectionError,
    TimeoutError,  # nuestro propio timeout
)

async def generate_with_retries(
    cliente, messages, params, intentos=3
) -> ModelResponse | None:
    """Pide la respuesta; si hay un error temporal, espera y reintenta. Nunca rompe el programa."""
    for intento in range(
        1, intentos + 1
    ):  # 🆕 v2: hasta 3 intentos (en la v1 era uno solo)
        try:
            async with asyncio.timeout(30):  # 🆕 v2: si tarda más de 30 s, cortamos
                return await cliente.generate(messages, params)  # igual que en la v1

        except ERRORES_TEMPORALES as error:  # 🆕 v2
            print(
                f"⚠️  Error temporal ({type(error).__name__}). Intento {intento} de {intentos}"
            )
            if intento < intentos:
                espera = (
                    2**intento
                )  # 2, 4 segundos... (backoff exponencial: cada vez esperamos el doble)
                await asyncio.sleep(espera)

        except (openai.APIError, anthropic.APIError) as error:  # 🆕 v2
            # Ej.: API key inválida. Reintentar no sirve: avisamos y seguimos
            print(f"❌ Error del proveedor: {type(error).__name__}: {error}")
            return None

    print("❌ No hubo respuesta después de varios intentos")  # 🆕 v2
    return None
