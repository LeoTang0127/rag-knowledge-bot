"""文件上傳與管理 API。"""
import io
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pypdf import PdfReader

from app.config import get_settings
from app.domain.splitter import split_text
from app.infrastructure.embedder import make_embedder
from app.infrastructure.vectorstore import VectorStore

router = APIRouter(prefix="/api/docs", tags=["docs"])


def _extract_text(filename: str, data: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(io.BytesIO(data))
        return "\n\n".join(p.extract_text() or "" for p in reader.pages)
    if suffix in {".md", ".txt", ".html"}:
        return data.decode("utf-8", errors="ignore")
    raise HTTPException(400, f"Unsupported file type: {suffix}")


@router.post("/upload")
async def upload(file: UploadFile = File(...), tag: str = Form("")):
    settings = get_settings()
    data = await file.read()
    text = _extract_text(file.filename or "doc", data)
    if not text.strip():
        raise HTTPException(400, "Document has no extractable text")

    chunks = split_text(text, settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        raise HTTPException(400, "Failed to split document")

    embedder = make_embedder(settings)
    store = VectorStore(settings)

    doc_id = f"doc_{uuid.uuid4().hex[:8]}"
    embeddings = embedder.embed([c.text for c in chunks])

    store.add(
        ids=[f"{doc_id}_{c.index}" for c in chunks],
        texts=[c.text for c in chunks],
        embeddings=embeddings,
        metadatas=[
            {
                "doc_id": doc_id,
                "title": file.filename or doc_id,
                "tag": tag,
                "chunk_index": c.index,
                "char_start": c.char_start,
                "char_end": c.char_end,
            }
            for c in chunks
        ],
    )

    return {
        "docId": doc_id,
        "title": file.filename,
        "chunks": len(chunks),
        "tag": tag,
    }


@router.get("")
def list_docs():
    settings = get_settings()
    store = VectorStore(settings)
    return store.list_docs()


@router.delete("/{doc_id}")
def delete_doc(doc_id: str):
    settings = get_settings()
    store = VectorStore(settings)
    store.delete_by_doc(doc_id)
    return {"deleted": doc_id}
