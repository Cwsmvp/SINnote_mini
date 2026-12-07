from typing import Any
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointIdsList, PointStruct, VectorParams

from app.config import settings


class QdrantService:
    def __init__(self) -> None:
        self.client = QdrantClient(url=settings.qdrant_url)
        self.collection_name = settings.qdrant_collection

    def ensure_collection(self, vector_size: int) -> None:
        """Tự động tạo collection theo đúng kích thước vector nếu chưa tồn tại."""
        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE,
                ),
            )

    def upsert_document(
        self,
        text: str,
        vector: list[float],
        metadata: dict[str, Any] | None = None,
    ) -> str:
        """Lưu tài liệu kèm vector embedding vào Qdrant."""
        self.ensure_collection(vector_size=len(vector))
        doc_id = str(uuid4())
        payload: dict[str, Any] = {"text": text}
        if metadata:
            payload["metadata"] = metadata

        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                PointStruct(
                    id=doc_id,
                    vector=vector,
                    payload=payload,
                )
            ],
        )
        return doc_id

    def search(self, query_vector: list[float], limit: int = 3) -> list[dict[str, Any]]:
        """Tìm top-k tài liệu gần nhất theo cosine similarity."""
        if not self.client.collection_exists(self.collection_name):
            return []

        result = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=limit,
        )

        hits: list[dict[str, Any]] = []
        for point in result.points:
            payload = point.payload or {}
            hits.append(
                {
                    "id": str(point.id),
                    "score": float(point.score),
                    "text": payload.get("text", ""),
                    "metadata": payload.get("metadata", {}),
                }
            )
        return hits

    def delete_document(self, doc_id: str) -> None:
        """Xóa một tài liệu theo ID."""
        if not self.client.collection_exists(self.collection_name):
            return
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=PointIdsList(points=[doc_id]),
        )

    def health_check(self) -> dict[str, Any]:
        """Kiểm tra kết nối Qdrant và thông tin collection."""
        collections = [c.name for c in self.client.get_collections().collections]
        exists = self.collection_name in collections
        points_count = 0
        if exists:
            info = self.client.get_collection(self.collection_name)
            points_count = info.points_count or 0
        return {
            "qdrant_url": settings.qdrant_url,
            "collection": self.collection_name,
            "collection_exists": exists,
            "points_count": points_count,
        }
