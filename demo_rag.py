import os
import requests
from loader import load_text_file
from chunker import chunk_text


QDRANT_BASE_URL = "http://localhost:6333"           
COLLECTION_NAME = "notebook_mini"                   
GEMINI_EMBEDDING_MODEL = "models/gemini-embedding-2"
GEMINI_CHAT_MODEL = "models/gemini-3.5-flash-lite"


qdrant_config = {
    "vectors": {
        "size": 3072,
        "distance": "Cosine",
    }
}


GEMINI_API_KEY= os.environ["GOOGLE_API_KEY"]

GEMINI_HEADER = {"Content-Type": "application/json", "x-goog-api-key": GEMINI_API_KEY}


check_collection_url = requests.get(f"{QDRANT_BASE_URL}/collections/{COLLECTION_NAME}")
if check_collection_url.status_code == 404:
    create_collection_url = requests.put(
        f"{QDRANT_BASE_URL}/collections/{COLLECTION_NAME}",
        json=qdrant_config
    )
    print("Created collection:", create_collection_url.json())
else:
    print(f"Collection '{COLLECTION_NAME}' already exists.")


file_name = "sample.txt"
loaded_text = load_text_file(file_name)
chunks = chunk_text(loaded_text, chunk_size=300, overlap=50)

notes = [
    {"id": i + 1, "title": f"{file_name}(chunk{i})", "text": chunk}
    for i, chunk in enumerate(chunks)
]


batch_url = f"https://generativelanguage.googleapis.com/v1beta/{GEMINI_EMBEDDING_MODEL}:batchEmbedContents"
batch_payload = {
    "requests": [
        {
            "model": GEMINI_EMBEDDING_MODEL,
            "content": {"parts": [{"text": f"title: {n['title']} | text: {n['text']}"}]}
        }
        for n in notes
    ]
}


res_batch = requests.post(batch_url, headers=GEMINI_HEADER, json=batch_payload)
res_batch.raise_for_status()

embeddings = res_batch.json()["embeddings"]


points = [
    {
        "id": note["id"],
        "vector": emb["values"],
        "payload": {"title": note["title"], "text": note["text"]}
    }
    for note, emb in zip(notes, embeddings)
]


res_upsert = requests.put(
    f"{QDRANT_BASE_URL}/collections/{COLLECTION_NAME}/points?wait=true",
    json={"points": points}
)
print("Lưu dữ liệu:", res_upsert.json())


query_text = "Lão Hạc là người như thế nào?"


embed_url = f"https://generativelanguage.googleapis.com/v1beta/{GEMINI_EMBEDDING_MODEL}:embedContent"
query_payload = {
    "model": GEMINI_EMBEDDING_MODEL,
    "content": {"parts": [{"text": f"task: search result | query: {query_text}"}]}
}


res_q = requests.post(embed_url, headers=GEMINI_HEADER, json=query_payload)
res_q.raise_for_status()
query_vector = res_q.json()["embedding"]["values"]


res_search = requests.post(
    f"{QDRANT_BASE_URL}/collections/{COLLECTION_NAME}/points/query",
    json={"query": query_vector, "limit": 3, "with_payload": True}
)


for hit in res_search.json()["result"]["points"]:
    print(f"\nKết quả tìm thấy (Điểm: {hit['score']:.4f}):")
    print(f"Tiêu đề: {hit['payload']['title']} - Nội dung: {hit['payload']['text']}")

hits = res_search.json()["result"]["points"]

context = "\n\n".join(hit["payload"]["text"] for hit in hits)

prompt = f"""Bạn là trợ lý trả lời câu hỏi dựa trên tài liệu.
Chỉ sử dụng thông tin trong phần Tài liệu dưới đây. Nếu không có thông tin, hãy nói rõ là không tìm thấy.
Tài liệu: {context}
Câu hỏi: {query_text}
Trả lời:"""

chat_url = f"https://generativelanguage.googleapis.com/v1beta/{GEMINI_CHAT_MODEL}:generateContent"
chat_payload = { "contents": [{"parts": [{"text": prompt}]}]}


res_chat = requests.post(chat_url, headers=GEMINI_HEADER, json=chat_payload)
res_chat.raise_for_status()
answer = res_chat.json()["candidates"][0]["content"]["parts"][0]["text"]
print("\nCâu trả lời từ AI:\n", answer)