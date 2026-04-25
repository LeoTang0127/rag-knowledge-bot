"""LLM 抽象 — 支援 Ollama / OpenAI / Anthropic，皆 streaming。"""
from typing import AsyncIterator, Protocol
import httpx
import json as _json
from app.config import Settings


class LLM(Protocol):
    async def stream(self, system: str, user: str) -> AsyncIterator[str]: ...


class OllamaLLM:
    def __init__(self, settings: Settings):
        self.base_url = settings.ollama_base_url
        self.model = settings.llm_model

    async def stream(self, system: str, user: str) -> AsyncIterator[str]:
        async with httpx.AsyncClient(timeout=300) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    "stream": True,
                },
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    obj = _json.loads(line)
                    chunk = obj.get("message", {}).get("content", "")
                    if chunk:
                        yield chunk
                    if obj.get("done"):
                        break


class OpenAILLM:
    def __init__(self, settings: Settings):
        from openai import AsyncOpenAI
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.llm_model

    async def stream(self, system: str, user: str) -> AsyncIterator[str]:
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            stream=True,
        )
        async for event in stream:
            delta = event.choices[0].delta.content
            if delta:
                yield delta


class AnthropicLLM:
    def __init__(self, settings: Settings):
        from anthropic import AsyncAnthropic
        self.client = AsyncAnthropic(api_key=settings.anthropic_api_key)
        self.model = settings.llm_model

    async def stream(self, system: str, user: str) -> AsyncIterator[str]:
        async with self.client.messages.stream(
            model=self.model,
            max_tokens=1024,
            system=system,
            messages=[{"role": "user", "content": user}],
        ) as stream:
            async for text in stream.text_stream:
                yield text


def make_llm(settings: Settings) -> LLM:
    p = settings.llm_provider.lower()
    if p == "ollama":
        return OllamaLLM(settings)
    if p == "openai":
        return OpenAILLM(settings)
    if p == "anthropic":
        return AnthropicLLM(settings)
    raise ValueError(f"Unknown LLM provider: {p}")
