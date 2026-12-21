from base import BaseLLMClient
from schemas import ModelResponse


class MockClient(BaseLLMClient):
    """Cliente local determinista, sin credenciales ni acceso a la red."""

    response = (
        "La entropia mide el numero de configuraciones microscopicas de un estado. "
        "En un sistema aislado tiende a aumentar."
    )

    async def generate(self, messages, params):
        return ModelResponse(provider="mock", content=self.response)

    async def stream(self, messages, params):
        for index, word in enumerate(self.response.split(" ")):
            yield (" " if index else "") + word
