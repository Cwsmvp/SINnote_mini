from functools import lru_cache
from typing import Any

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.gemini_service import GeminiService
from app.qdrant_service import QdrantService

app = FastAPI(
    title="SinAPI - Gemini & Qdrant Mini RAG",
    description="Mini project gọi Google Gemini API (Embedding + Chat) kết hợp Qdrant Vector DB.",
    version="0.1.0",
)


@lru_cache
def get_gemini_service() -> GeminiService:
    return GeminiService()


@lru_cache
def get_qdrant_service() -> QdrantService:
    return QdrantService()


class DocumentIn(BaseModel):
    text: str = Field(..., min_length=1, description="Nội dung văn bản cần lưu")
    metadata: dict[str, Any] | None = Field(
        default=None, description="Thông tin bổ sung (ví dụ: title, source, tags)"
    )


class SearchIn(BaseModel):
    query: str = Field(..., min_length=1, description="Câu truy vấn tìm kiếm")
    top_k: int = Field(default=3, ge=1, le=20)


class AskIn(BaseModel):
    question: str = Field(..., min_length=1, description="Câu hỏi cần trả lời theo RAG")
    top_k: int = Field(default=3, ge=1, le=20)


@app.get("/health")
def health(qdrant: QdrantService = Depends(get_qdrant_service)) -> dict[str, Any]:
    try:
        return {"status": "ok", "qdrant": qdrant.health_check()}
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Không kết nối được tới Qdrant: {exc}",
        ) from exc


@app.post("/documents")
def add_document(
    body: DocumentIn,
    gemini: GeminiService = Depends(get_gemini_service),
    qdrant: QdrantService = Depends(get_qdrant_service),
) -> dict[str, Any]:
    try:
        vector = gemini.embed_document(body.text)
        doc_id = qdrant.upsert_document(
            text=body.text,
            vector=vector,
            metadata=body.metadata,
        )
        return {
            "id": doc_id,
            "vector_dim": len(vector),
            "message": "Đã lưu tài liệu vào Qdrant thành công.",
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.delete("/documents/{doc_id}")
def delete_document(
    doc_id: str,
    qdrant: QdrantService = Depends(get_qdrant_service),
) -> dict[str, str]:
    try:
        qdrant.delete_document(doc_id)
        return {"id": doc_id, "message": "Đã xóa tài liệu."}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/search")
def search_documents(
    body: SearchIn,
    gemini: GeminiService = Depends(get_gemini_service),
    qdrant: QdrantService = Depends(get_qdrant_service),
) -> dict[str, Any]:
    try:
        query_vector = gemini.embed_query(body.query)
        results = qdrant.search(query_vector=query_vector, limit=body.top_k)
        return {"query": body.query, "results": results}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/ask")
def ask_rag(
    body: AskIn,
    gemini: GeminiService = Depends(get_gemini_service),
    qdrant: QdrantService = Depends(get_qdrant_service),
) -> dict[str, Any]:
    try:
        query_vector = gemini.embed_query(body.question)
        hits = qdrant.search(query_vector=query_vector, limit=body.top_k)
        contexts = [h["text"] for h in hits if h["text"]]
        answer = gemini.generate_answer(question=body.question, contexts=contexts)
        return {
            "question": body.question,
            "answer": answer,
            "sources": hits,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
