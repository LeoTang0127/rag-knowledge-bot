"""對話 API — SSE Streaming，含引用來源。"""
import json
from fastapi import APIRouter
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse

from app.config import get_settings
from app.domain.prompt import SYSTEM_PROMPT, build_user_prompt
from app.domain.retriever import Retriever
from app.infrastructure.embedder import make_embedder
from app.infrastructure.llm import make_llm
from app.infrastructure.vectorstore import VectorStore

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    top_k: int = Field(4, ge=1, le=10)
    tag: str | None = None


@router.post("/chat")
async def chat(req: ChatRequest):
    settings = get_settings()
    embedder = make_embedder(settings)
    store = VectorStore(settings)
    retriever = Retriever(embedder, store)
    llm = make_llm(settings)

    where = {"tag": req.tag} if req.tag else None
    chunks = retriever.retrieve(req.question, top_k=req.top_k, where=where)

    contexts = [
        {
            "index": i + 1,
            "text": c.text,
            "source": f"{c.title} (chunk {c.chunk_index})",
        }
        for i, c in enumerate(chunks)
    ]

    sources_payload = [
        {
            "index": i + 1,
            "docId": c.doc_id,
            "title": c.title,
            "chunkIndex": c.chunk_index,
            "score": round(c.score, 4),
        }
        for i, c in enumerate(chunks)
    ]

    user_prompt = build_user_prompt(req.question, contexts)

    async def event_gen():
        # 先送來源
        yield {"event": "sources", "data": json.dumps(sources_payload, ensure_ascii=False)}

        # LLM streaming
        async for piece in llm.stream(SYSTEM_PROMPT, user_prompt):
            yield {"event": "chunk", "data": json.dumps({"text": piece}, ensure_ascii=False)}

        yield {"event": "done", "data": "{}"}

    return EventSourceResponse(event_gen())
