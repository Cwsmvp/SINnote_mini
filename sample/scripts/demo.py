"""Script demo nhanh: nạp vài tài liệu mẫu vào Qdrant qua FastAPI rồi hỏi đáp RAG.

Chạy sau khi đã bật Qdrant (`docker compose up -d`) và FastAPI (`uvicorn app.main:app --reload`).
"""

import httpx

BASE_URL = "http://localhost:8000"

SAMPLE_DOCUMENTS = [
    {
        "text": "Qdrant là một vector database mã nguồn mở viết bằng Rust, hỗ trợ tìm kiếm tương đồng ngữ nghĩa tốc độ cao và lọc theo metadata payload.",
        "metadata": {"topic": "qdrant", "lang": "vi"},
    },
    {
        "text": "Google Gemini API cung cấp các model tạo embedding (như gemini-embedding-001) và model sinh ngôn ngữ (như gemini-2.5-flash) thông qua SDK chính thức google-genai.",
        "metadata": {"topic": "gemini", "lang": "vi"},
    },
    {
        "text": "RAG (Retrieval-Augmented Generation) kết hợp bước truy xuất tài liệu liên quan từ vector database và đưa vào prompt để LLM trả lời chính xác hơn, giảm ảo giác.",
        "metadata": {"topic": "rag", "lang": "vi"},
    },
]


def main() -> None:
    with httpx.Client(base_url=BASE_URL, timeout=60.0) as client:
        print("1. Kiểm tra /health ...")
        res = client.get("/health")
        res.raise_for_status()
        print("  ", res.json())

        print("\n2. Nạp tài liệu mẫu vào Qdrant ...")
        for doc in SAMPLE_DOCUMENTS:
            r = client.post("/documents", json=doc)
            r.raise_for_status()
            data = r.json()
            print(f"   - Saved id={data['id']} (dim={data['vector_dim']})")

        question = "Qdrant được viết bằng ngôn ngữ gì và RAG giúp ích gì cho LLM?"
        print(f"\n3. Hỏi đáp RAG: {question}")
        ask_res = client.post("/ask", json={"question": question, "top_k": 3})
        ask_res.raise_for_status()
        result = ask_res.json()

        print("\n--- Câu trả lời ---")
        print(result["answer"])
        print("\n--- Nguồn tham khảo ---")
        for src in result["sources"]:
            print(f"- [score={src['score']:.4f}] {src['text']}")


if __name__ == "__main__":
    main()
