# SinAPI — Mini RAG Project với Google Gemini API & Qdrant

Mini project mẫu bằng Python + FastAPI kết hợp:
- **Google Gemini API** (`google-genai` SDK): tạo vector embedding (`gemini-embedding-001`) và sinh câu trả lời (`gemini-2.5-flash`).
- **Qdrant** chạy qua Docker local (`localhost:6333`): lưu trữ vector và tìm kiếm tương đồng ngữ nghĩa (Cosine Similarity).

## Cấu trúc thư mục

```text
SinAPI/
├── app/
│   ├── __init__.py
│   ├── config.py          # Đọc cấu hình từ .env
│   ├── gemini_service.py  # Gọi Google Gemini API (embedding + chat)
│   ├── qdrant_service.py  # Làm việc với Qdrant (collection, upsert, search, delete)
│   └── main.py            # FastAPI endpoints (/health, /documents, /search, /ask)
├── scripts/
│   └── demo.py            # Script test nhanh toàn bộ luồng RAG
├── docker-compose.yml     # Chạy Qdrant local
├── requirements.txt       # Thư viện Python
└── .env.example           # Mẫu biến môi trường
```

## Hướng dẫn chạy

### 1. Chạy Qdrant bằng Docker

```powershell
docker compose up -d
```

Sau khi chạy, bạn có thể mở Qdrant Dashboard tại: `http://localhost:6333/dashboard`

### 2. Tạo môi trường ảo Python & cài thư viện

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Cấu hình API Key

Copy file `.env.example` thành `.env`:

```powershell
Copy-Item .env.example .env
```

Mở `.env` và điền `GEMINI_API_KEY` (lấy miễn phí tại [Google AI Studio](https://aistudio.google.com/apikey)).

### 4. Chạy FastAPI server

```powershell
uvicorn app.main:app --reload
```

Mở Swagger UI để test trực tiếp các API tại: `http://localhost:8000/docs`

### 5. Chạy thử script demo (tùy chọn)

Mở một terminal mới (đã kích hoạt `.venv`) và chạy:

```powershell
python scripts/demo.py
```

## Các API Endpoints

| Method | Endpoint | Mô tả |
| :--- | :--- | :--- |
| `GET` | `/health` | Kiểm tra kết nối Qdrant và số lượng điểm dữ liệu |
| `POST` | `/documents` | Tạo embedding bằng Gemini và lưu văn bản vào Qdrant |
| `DELETE` | `/documents/{doc_id}` | Xóa một tài liệu theo ID |
| `POST` | `/search` | Tìm kiếm ngữ nghĩa top-k văn bản gần nhất |
| `POST` | `/ask` | Hỏi đáp RAG: tìm ngữ cảnh trong Qdrant rồi gọi Gemini trả lời |
