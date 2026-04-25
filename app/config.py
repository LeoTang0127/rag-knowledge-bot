"""應用設定 — 從環境變數或 .env 讀取。"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LLM
    llm_provider: str = "ollama"          # ollama / openai / anthropic
    llm_model: str = "llama3.2:3b"
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    ollama_base_url: str = "http://localhost:11434"

    # Embedding
    embed_provider: str = "ollama"
    embed_model: str = "nomic-embed-text"

    # Vector store
    chroma_path: str = "./data/chroma"
    collection_name: str = "knowledge"

    # Chunking
    chunk_size: int = 800
    chunk_overlap: int = 100

    # Retrieval
    top_k: int = 4
    use_mmr: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
