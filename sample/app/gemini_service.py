from google import genai
from google.genai import types

from app.config import settings


class GeminiService:
    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise ValueError(
                "Thiếu GEMINI_API_KEY. Hãy copy .env.example thành .env và điền API key."
            )
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.embedding_model = settings.gemini_embedding_model
        self.chat_model = settings.gemini_chat_model

    def embed_document(self, text: str) -> list[float]:
        """Tạo vector embedding cho tài liệu cần lưu vào Qdrant."""
        return self._embed(text, task_type="RETRIEVAL_DOCUMENT")

    def embed_query(self, query: str) -> list[float]:
        """Tạo vector embedding cho câu truy vấn tìm kiếm."""
        return self._embed(query, task_type="RETRIEVAL_QUERY")

    def _embed(self, text: str, task_type: str) -> list[float]:
        response = self.client.models.embed_content(
            model=self.embedding_model,
            contents=text,
            config=types.EmbedContentConfig(task_type=task_type),
        )
        if not response.embeddings or not response.embeddings[0].values:
            raise RuntimeError("Gemini API không trả về vector embedding.")
        return list(response.embeddings[0].values)

    def generate_answer(self, question: str, contexts: list[str]) -> str:
        """Sinh câu trả lời RAG dựa trên các đoạn ngữ cảnh truy xuất từ Qdrant."""
        if not contexts:
            return "Không tìm thấy tài liệu liên quan trong Qdrant để trả lời câu hỏi này."

        joined_context = "\n\n".join(
            f"[Tài liệu {i + 1}]\n{ctx}" for i, ctx in enumerate(contexts)
        )
        prompt = (
            "Bạn là trợ lý AI trả lời câu hỏi dựa trên tài liệu được cung cấp.\n"
            "Chỉ sử dụng thông tin có trong phần Ngữ cảnh bên dưới. "
            "Nếu ngữ cảnh không đủ thông tin, hãy nói rõ là bạn không tìm thấy thông tin phù hợp.\n\n"
            f"### Ngữ cảnh:\n{joined_context}\n\n"
            f"### Câu hỏi:\n{question}\n\n"
            "### Trả lời:"
        )

        response = self.client.models.generate_content(
            model=self.chat_model,
            contents=prompt,
        )
        return (response.text or "").strip()
