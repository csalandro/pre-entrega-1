from openai import AsyncOpenAI

from base import BaseLLMClient
from config import Settings
from schemas import ModelResponse

def options(params):
    extra = {"max_completion_tokens": params.max_tokens}
    
    if params.temperature is not None:
        extra["temperature"] = params.temperature
    return extra

class OpenAIClient(BaseLLMClient):
    def __init__(self, settings: Settings):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key.get_secret_value(), max_retries=0)
        self.model = settings.openai_model

    async def generate(self, messages, params):
        resp = await self.client.chat.completions.create(
            model=self.model,
            messages=[m.model_dump() for m in messages],
            **options(params),
        )
        text = resp.choices[0].message.content
        return ModelResponse(provider="openai", content=text)

    async def stream(self, messages, params):
        resp = await self.client.chat.completions.create(
            model=self.model,
            messages=[m.model_dump() for m in messages],
            stream = True,
            **options(params)
        )
        async with resp as response:
            async for chunk in response:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content