import os
import requests


QDRANT_BASE_URL = "http://localhost:6333"           
COLLECTION_NAME = "notebook_mini"                   
GEMINI_EMBEDDING_MODEL = "models/gemini-embedding-2"  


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


notes = [
    {"id": 1, "title": "Ôn tập Giải tích", "text": "Đa thức nội suy Newton dùng tỉ hiệu số cho các mốc bất kỳ."},
    {"id": 2, "title": "Cấu hình Qdrant", "text": "Qdrant chạy cục bộ qua Docker trên cổng 6333 với volume qdrant_data."},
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


query_text = "Qdrant lưu dữ liệu ở đâu?"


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
    json={"query": query_vector, "limit": 1, "with_payload": True}
)


for hit in res_search.json()["result"]["points"]:
    print(f"\nKết quả tìm thấy (Điểm: {hit['score']:.4f}):")
    print(f"Tiêu đề: {hit['payload']['title']} - Nội dung: {hit['payload']['text']}")