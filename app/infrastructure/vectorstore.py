"""ChromaDB 包裝 — 提供 add / query / delete。"""
from dataclasses import dataclass

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import Settings


@dataclass
class RetrievedChunk:
    text: str
    doc_id: str
    title: str
    chunk_index: int
    score: float
    metadata: dict


class VectorStore:
    def __init__(self, settings: Settings):
        self.client = chromadb.PersistentClient(
            path=settings.chroma_path,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name=settings.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add(
        self,
        ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
    ) -> None:
        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def query(
        self,
        embedding: list[float],
        top_k: int = 4,
        where: dict | None = None,
    ) -> list[RetrievedChunk]:
        result = self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
            where=where,
        )
        chunks: list[RetrievedChunk] = []
        if not result["documents"]:
            return chunks
        for text, meta, dist in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        ):
            chunks.append(RetrievedChunk(
                text=text,
                doc_id=meta.get("doc_id", ""),
                title=meta.get("title", ""),
                chunk_index=meta.get("chunk_index", 0),
                score=1 - dist,        # cosine: dist 0=同一向量，1=正交
                metadata=meta,
            ))
        return chunks

    def delete_by_doc(self, doc_id: str) -> None:
        self.collection.delete(where={"doc_id": doc_id})

    def list_docs(self) -> list[dict]:
        # 拉所有 metadata，依 doc_id 聚合
        all_meta = self.collection.get()["metadatas"] or []
        docs: dict[str, dict] = {}
        for m in all_meta:
            did = m.get("doc_id")
            if not did:
                continue
            if did not in docs:
                docs[did] = {
                    "doc_id": did,
                    "title": m.get("title", ""),
                    "tag": m.get("tag", ""),
                    "chunks": 0,
                }
            docs[did]["chunks"] += 1
        return list(docs.values())
