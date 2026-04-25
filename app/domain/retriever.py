"""檢索層 — 把使用者問題轉成 query embedding，到 vector store 取 top-k。"""
from app.infrastructure.embedder import Embedder
from app.infrastructure.vectorstore import VectorStore, RetrievedChunk


class Retriever:
    def __init__(self, embedder: Embedder, store: VectorStore):
        self.embedder = embedder
        self.store = store

    def retrieve(
        self,
        question: str,
        top_k: int = 4,
        where: dict | None = None,
    ) -> list[RetrievedChunk]:
        embeddings = self.embedder.embed([question])
        return self.store.query(embedding=embeddings[0], top_k=top_k, where=where)
