from anthropic import NOT_GIVEN, AsyncAnthropic

from base import BaseLLMClient
from config import Settings
from schemas import ModelResponse

def divide_system(messages):
    system = " ".join(m.content for m in messages if m.role == "system")
    remaining = [
        m.model_dump() for m in messages if m.role != "system"
    ]

    return (
        system or NOT_GIVEN,
        remaining
    )

class AnthropicClient(BaseLLMClient):
    def __init__(self, settings: Settings):
        self.client = AsyncAnthropic(
            api_key=settings.anthropic_api_key.get_secret_value(), max_retries=0
        )
        self.model = settings.anthropic_model

    async def generate(self, messages, params):
        system, remaining = divide_system(messages)
        resp = await self.client.messages.create(
            model=self.model,
            system=system,
            messages=remaining,
            max_tokens=params.max_tokens,
        )
        text = resp.content[0].text
        return ModelResponse(provider="anthropic", content=text)

    async def stream(self, messages, params):
        system, remaining = divide_system(messages)
        async with self.client.messages.stream(
            model=self.model,
            system=system,
            messages=remaining,
            max_tokens=params.max_tokens,
        ) as response:
            async for portion in response.text_stream:
                yield portion