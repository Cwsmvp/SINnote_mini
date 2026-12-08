# Mini RAG Project — Đọc tài liệu & Hỏi đáp với Google Gemini API + Qdrant

> **Trạng thái dự án:** Đang phát triển (Work in Progress) — cấu trúc và hướng dẫn có thể sẽ tiếp tục được cập nhật trong các phiên bản sau.

## 1. Giới thiệu

Project này được xây dựng nhằm mục tiêu giúp **người dùng cuối (end-user)** có thể:
1. Đưa vào các tệp tài liệu (file văn bản/ghi chú).
2. Đặt câu hỏi bằng ngôn ngữ tự nhiên liên quan đến nội dung trong file.
3. Hệ thống tự động tìm các đoạn thông tin liên quan nhất trong **Qdrant** rồi gửi kèm cho **Google Gemini AI** để tổng hợp và trả lời chính xác cho người dùng (mô hình **RAG — Retrieval-Augmented Generation**).

### Tiến độ hiện tại
- [x] Đọc dữ liệu từ file `.txt` và chuẩn hóa Unicode tiếng Việt (`loader.py`).
- [x] Chia nhỏ văn bản thành các chunk có gối đầu `overlap` (`chunker.py`).
- [x] Khởi tạo collection trong Qdrant và lưu trữ vector (`upsert`).
- [x] Gọi Google Gemini Embedding API (REST) để chuyển văn bản và câu hỏi thành vector.
- [x] Tìm kiếm ngữ nghĩa (Semantic Search) trong Qdrant để truy xuất top-k đoạn văn bản liên quan.
- [x] Gửi các đoạn ngữ cảnh tìm được sang Gemini Chat API (`generateContent`) để sinh câu trả lời hoàn chỉnh cho người dùng.
- [ ] Hỗ trợ đọc thêm định dạng `.pdf`, `.docx` và tối ưu cắt chunk theo câu/đoạn văn.
- [ ] Tách cấu hình `.env`, thêm `docker-compose.yml` và đóng gói giao diện / FastAPI cho người dùng cuối.

---

## 2. Yêu cầu chuẩn bị

Trước khi chạy project, máy của bạn cần có sẵn:
- **Python 3.10+**
- **Docker Desktop** (để chạy Qdrant Vector Database cục bộ trên cổng `6333`)
- **Google Gemini API Key** (tạo miễn phí tại [Google AI Studio](https://aistudio.google.com/apikey))

---

## 3. Hướng dẫn cài đặt và chạy từ đầu

### Bước 1: Mở Docker Desktop & khởi chạy Qdrant

Mở ứng dụng **Docker Desktop** trước, sau đó chạy lệnh trong PowerShell:

- **Lần đầu tiên** (tạo và chạy container Qdrant):
  ```powershell
  docker run -d --name qdrant -p 6333:6333 -p 6334:6334 -v qdrant_data:/qdrant/storage qdrant/qdrant
  ```
- **Các lần chạy sau** (nếu container `qdrant` đã tồn tại nhưng đang tắt):
  ```powershell
  docker start qdrant
  ```

Kiểm tra Qdrant đã chạy bằng lệnh `docker ps` hoặc mở giao diện quản lý tại: `http://localhost:6333/dashboard`

### Bước 2: Cài đặt thư viện Python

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

### Bước 4: Chuẩn bị tài liệu & chạy chương trình

Đảm bảo file `sample.txt` nằm cùng thư mục với `demo_rag.py`, sau đó chạy:

```powershell
python demo_rag.py
```

---

## 4. Cấu trúc dự án hiện tại

```text
SinAPI/
├── loader.py          # Đọc file văn bản (.txt) và chuẩn hóa Unicode tiếng Việt (NFC)
├── chunker.py         # Cắt văn bản dài thành các đoạn nhỏ (chunk) có độ gối đầu (overlap)
├── demo_rag.py        # Luồng RAG chính: Load -> Chunk -> Gemini Embed -> Qdrant -> Gemini Chat
├── sample.txt         # File văn bản mẫu để thử nghiệm hỏi đáp
├── requirements.txt   # Danh sách thư viện Python cần cài
└── README.md          # Tài liệu hướng dẫn dự án
```
