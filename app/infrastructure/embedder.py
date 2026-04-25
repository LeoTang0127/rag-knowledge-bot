"""Embedding 抽象 — 支援 Ollama / OpenAI。"""
from typing import Protocol
import httpx
from app.config import Settings


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


class OllamaEmbedder:
    def __init__(self, settings: Settings):
        self.base_url = settings.ollama_base_url
        self.model = settings.embed_model

    def embed(self, texts: list[str]) -> list[list[float]]:
        # Ollama 一次只接受一筆，所以迴圈呼叫
        out: list[list[float]] = []
        with httpx.Client(timeout=60) as client:
            for t in texts:
                r = client.post(
                    f"{self.base_url}/api/embeddings",
                    json={"model": self.model, "prompt": t},
                )
                r.raise_for_status()
                out.append(r.json()["embedding"])
        return out


class OpenAIEmbedder:
    def __init__(self, settings: Settings):
        from openai import OpenAI

        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.embed_model

    def embed(self, texts: list[str]) -> list[list[float]]:
        resp = self.client.embeddings.create(model=self.model, input=texts)
        return [d.embedding for d in resp.data]


def make_embedder(settings: Settings) -> Embedder:
    p = settings.embed_provider.lower()
    if p == "ollama":
        return OllamaEmbedder(settings)
    if p == "openai":
        return OpenAIEmbedder(settings)
    raise ValueError(f"Unknown embed provider: {p}")
