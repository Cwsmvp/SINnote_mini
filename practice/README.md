# Mini RAG Project — Đọc tài liệu & Hỏi đáp với Google Gemini API + Qdrant

> **Trạng thái dự án:** Đang phát triển (Work in Progress) — cấu trúc và hướng dẫn có thể sẽ tiếp tục được cập nhật trong các phiên bản sau.

## 1. Giới thiệu

Project này được xây dựng nhằm mục tiêu giúp **người dùng cuối (end-user)** có thể:
1. Đưa vào các tệp tài liệu (file văn bản/ghi chú).
2. Đặt câu hỏi bằng ngôn ngữ tự nhiên liên quan đến nội dung trong file.
3. Hệ thống tự động tìm các đoạn thông tin liên quan nhất trong **Qdrant** rồi gửi kèm cho **Google Gemini AI** để tổng hợp và trả lời chính xác cho người dùng (mô hình **RAG — Retrieval-Augmented Generation**).

### Tiến độ hiện tại
- [x] Khởi tạo collection trong Qdrant và lưu trữ vector (`upsert`).
- [x] Gọi Google Gemini Embedding API (REST) để chuyển văn bản và câu hỏi thành vector.
- [x] Tìm kiếm ngữ nghĩa (Semantic Search) trong Qdrant để truy xuất đoạn văn bản liên quan.
- [ ] Đọc dữ liệu trực tiếp từ file (`.txt`, `.pdf`, ...) và chia nhỏ văn bản (chunking).
- [ ] Gửi các đoạn text tìm được từ Qdrant sang Gemini Chat API (`generateContent`) để sinh câu trả lời hoàn chỉnh cho người dùng.
- [ ] Tách cấu hình `.env` và đóng gói giao diện / API cho người dùng cuối.

---

## 2. Yêu cầu chuẩn bị

Trước khi chạy project, máy của bạn cần có sẵn:
- **Python 3.10+**
- **Docker Desktop** (để chạy Qdrant Vector Database cục bộ trên cổng `6333`)
- **Google Gemini API Key** (tạo miễn phí tại [Google AI Studio](https://aistudio.google.com/apikey))

---

## 3. Hướng dẫn cài đặt và chạy thử

### Bước 1: Khởi chạy Qdrant bằng Docker

```powershell
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 -v qdrant_data:/qdrant/storage qdrant/qdrant
```

Sau khi chạy xong, bạn có thể mở giao diện quản lý Qdrant tại: `http://localhost:6333/dashboard`

### Bước 2: Tạo môi trường ảo Python & cài đặt thư viện

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

*(Nếu dùng macOS / Linux, kích hoạt môi trường ảo bằng lệnh `source .venv/bin/activate`)*

### Bước 3: Thiết lập biến môi trường API Key

Trên Windows PowerShell:

```powershell
$env:GOOGLE_API_KEY="YOUR_GEMINI_API_KEY"
```

Trên macOS / Linux (Bash/Zsh):

```bash
export GOOGLE_API_KEY="YOUR_GEMINI_API_KEY"
```

### Bước 4: Chạy script demo hiện tại

```powershell
python demo_rag.py
```

---

## 4. Cấu trúc hiện tại

```text
practice/
├── demo_rag.py        # Script thử nghiệm luồng Embedding -> Qdrant Upsert -> Semantic Search
├── requirements.txt   # Danh sách thư viện Python cần cài
└── README.md          # Tài liệu hướng dẫn dự án
```
