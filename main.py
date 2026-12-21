import asyncio

import anthropic
import openai

from llm_fabric import AsyncLLMManager
from schemas import ChatMessage, ModelConfig


async def main():
    try:
        cliente = AsyncLLMManager()
    except ValueError as error:  # por ejemplo: falta la API key
        print(f"❌ {error}")
        return

    mensajes = [
        ChatMessage(
            role="system",
            content="Sos un profesor de física. Respondé en dos oraciones.",
        ),
        ChatMessage(role="user", content="¿Qué es la entropía?"),
    ]
    params = ModelConfig(max_tokens=1000)  # sin temperature: cada modelo usa su valor por defecto

    # 1) Modo normal: esperamos la respuesta completa
    print("--- Modo normal ---")
    try:
        respuesta = await cliente.generate(mensajes, params)
        print(f"[{respuesta.provider}] {respuesta.content}")
    except (openai.APIError, anthropic.APIError, TimeoutError) as error:
        print(f"No se pudo generar la respuesta: {type(error).__name__}")

    # 2) Modo streaming: mostramos cada pedacito apenas llega
    print("\n--- Modo streaming ---")
    try:
        async for pedazo in cliente.stream(mensajes, params):
            print(
                pedazo, end="", flush=True
            )  # end="": no salta de línea; flush: muestra ya
        print()
    except (openai.APIError, anthropic.APIError, TimeoutError) as error:
        print(f"\n❌ Se cortó el streaming: {type(error).__name__}")


if __name__ == "__main__":
    asyncio.run(main())  # arranca el event loop y ejecuta main()
