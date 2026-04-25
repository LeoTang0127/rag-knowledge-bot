"""FastAPI 主程式。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat, docs, health

app = FastAPI(
    title="RAG Knowledge Bot",
    version="0.1.0",
    description="RAG 知識庫客服 — Python + FastAPI + LangChain + ChromaDB",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(docs.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {
        "name": "RAG Knowledge Bot",
        "docs": "/docs",
        "endpoints": ["/api/docs", "/api/chat", "/healthz"],
    }
