<div align="center">

# 🎤 SpeakCV — AI Interview Coach & ATS CV Copilot

**Luyện tập phỏng vấn 1-1 bằng giọng nói & văn bản cùng AI HR, nhận chấm điểm chi tiết theo tiêu chí STAR và tối ưu CV chuẩn ATS cho từng Job Description.**

[![CI Status](https://github.com/thanhheo7749-ui/SpeakCV/actions/workflows/ci.yml/badge.svg)](https://github.com/thanhheo7749-ui/SpeakCV/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Next.js 16](https://img.shields.io/badge/Frontend-Next.js%2016%20%7C%20Tailwind-000000?logo=nextdotjs)](./src/frontend)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%7C%20Python%203.11+-009688?logo=fastapi)](./src/backend)
[![Multi-DB](https://img.shields.io/badge/Database-PostgreSQL%20%7C%20MySQL%20%7C%20SQLite-336791?logo=postgresql)](#%EF%B8%8F-ki%E1%BA%BFn-tr%C3%BAc-h%E1%BB%87-th%E1%BB%91ng)

[Tính năng nổi bật](#-tính-năng-nổi-bật) •
[Ảnh giao diện](#-giao-diện-thực-tế) •
[Kiến trúc hệ thống](#%EF%B8%8F-kiến-trúc-hệ-thống) •
[Chạy local 1 phút](#-chạy-nhanh-trên-máy-local) •
[Deploy miễn phí 0đ](#-triển-khai-bản-live-demo-0đ-vercel--render)

</div>

---

## ✨ Tính năng nổi bật

- **🎙️ Phòng phỏng vấn AI thời gian thực (Level-5 Coaching):** Tương tác bằng giọng nói (Groq Whisper STT + Edge TTS) hoặc văn bản; tự động phân tích độ chính xác, chiều sâu, mạch lạc (`PlannerSignals`) và chọn câu hỏi xoáy sâu theo JD + Master CV.
- **🧠 AI Gateway chống gián đoạn (Multi-Provider Fallback):** Ưu tiên **Google Gemini REST v1beta** → dự phòng **OpenAI-compatible** → dự phòng **Demo AI Song ngữ (VI/EN)** giúp ứng dụng không bao giờ sập 500 khi chưa gắn key hoặc hết quota.
- **📄 Bộ công cụ ATS CV Copilot:** Trích xuất & chuẩn hóa Master CV từ PDF/DOCX, chấm điểm ATS theo JD (streaming Markdown), viết lại CV (Makeover), tùy biến CV theo từng JD (Tailor) và xuất PDF sắc nét.
- **📊 Thống kê năng lực & Ngân hàng câu hỏi:** Theo dõi điểm trung bình, điểm cao nhất, xu hướng tiến bộ bằng biểu đồ Recharts và luyện tập với bộ câu hỏi thực tế theo công ty (VNG, Shopee, Grab, FPT Software, Momo...).
- **🌐 Song ngữ Việt – Anh & Dark/Light Mode:** Chuyển đổi tức thì **VI | EN** và **Dark / Light** đồng nhất trên mọi trang, lưu trạng thái tự động.
- **⚡ Trải nghiệm Dùng thử 1-Click (Demo Tester Mode):** Tự động seed tài khoản dùng thử (`demo@speakcv.app`), JD mẫu, câu hỏi phỏng vấn và chế độ Demo Sandbox nâng cấp Pro 0đ để nhà tuyển dụng / người đánh giá test ngay trong 10 giây.
- **🔐 Bảo mật chuẩn Production:** Xác thực JWT (Argon2 hashing) trên cả REST và WebSocket Live Support, rate limiting theo IP/User cho mọi API AI, giới hạn dung lượng upload 10MB, chặn `SECRET_KEY` yếu ở môi trường production và healthcheck `/health`.

---

## 🖼️ Giao diện thực tế

### 1. Trang chủ — Song ngữ Việt/Anh & Dark/Light Mode
| Giao diện Tối (Tiếng Việt) | Giao diện Sáng (English) |
| :---: | :---: |
| ![SpeakCV Landing Dark VI](./docs/images/landing-dark.png) | ![SpeakCV Landing Light EN](./docs/images/landing-light-en.png) |

### 2. Phòng Phỏng vấn AI (Level-5 Planner Signals & Live Cues)
![SpeakCV Interview Studio](./docs/images/interview-room.png)

### 3. Thống kê tiến bộ cá nhân (Analytics Dashboard)
![SpeakCV Personal Dashboard](./docs/images/dashboard-analytics.png)

### 4. Hồ sơ Master CV & Ngân hàng Câu hỏi theo Công ty
| Hồ sơ ứng viên & Master CV | Ngân hàng câu hỏi phỏng vấn |
| :---: | :---: |
| ![SpeakCV Profile Master CV](./docs/images/profile-master-cv.png) | ![SpeakCV Question Bank](./docs/images/question-bank.png) |

---

## 🏗️ Kiến trúc hệ thống

### Tổng quan kiến trúc triển khai (Free Cloud Stack)

```mermaid
flowchart LR
    User["👤 Ứng viên / Người test<br/>(Web Browser: Voice / Text / CV)"]

    subgraph FE["Frontend — Vercel (Next.js 16 + Tailwind)"]
        UI["Pages: Landing / Interview / Profile<br/>Dashboard / Questions / Admin"]
        CTX["Contexts: Auth • Theme • Language (VI/EN)"]
        API["Typed API Client + WebSocket"]
        UI --> CTX --> API
    end

    subgraph BE["Backend — Render / Docker (FastAPI)"]
        RL["Rate Limiter + Upload Guard (10MB)"]
        AUTH["JWT Auth (Argon2) + RBAC"]
        ROUTES["Routers: Interview • CV • Profile<br/>Stats • Questions • Support WS • Payment • Admin"]
        L5["Level-5 Interview Engine<br/>(Nunchi • Turn Evaluator • Question Planner • GraphRAG)"]
        RL --> AUTH --> ROUTES --> L5
    end

    subgraph AI["Resilient AI Gateway"]
        GEM["1️⃣ Google Gemini<br/>(REST v1beta)"]
        OAI["2️⃣ OpenAI-Compatible<br/>(Fallback)"]
        DEMO["3️⃣ Demo AI Provider<br/>(Bilingual Fallback)"]
        SPEECH["Groq Whisper (STT) + Edge TTS"]
        GEM -. timeout/quota .-> OAI -. unavailable .-> DEMO
    end

    subgraph DB["Multi-Database Layer (SQLAlchemy 2.0)"]
        PG["PostgreSQL (Render / Neon)<br/>MySQL 8 (Docker)<br/>SQLite (Zero-setup Local & CI)"]
    end

    User <--> FE
    API <-->|"HTTPS REST + WS (?token=JWT)"| RL
    L5 <--> GEM
    ROUTES <--> SPEECH
    ROUTES <--> DB
```

### Luồng xử lý một lượt Phỏng vấn AI (`POST /api/chat`)

```mermaid
sequenceDiagram
    autonumber
    actor Candidate as 👤 Ứng viên
    participant FE as Next.js Client
    participant BE as FastAPI /api/chat
    participant L5 as Level-5 Analyzer & Planner
    participant AI as AI Gateway (Gemini → OpenAI → Demo)
    participant TTS as Edge TTS

    Candidate->>FE: Trả lời bằng giọng nói hoặc văn bản
    FE->>BE: POST /api/chat (Bearer JWT + JD + History + Context)
    BE->>BE: Kiểm tra Rate Limit & Credit người dùng
    BE->>L5: Phân tích Transcript, Speaking Signals, Turn Scores & GraphRAG
    L5-->>BE: Next Topic + Why Selected + Live Cues
    BE->>AI: Gọi LLM kèm Dynamic Cognitive Prompt
    AI-->>BE: Câu trả lời HR + Provider metadata
    BE->>TTS: Chuyển văn bản thành giọng nói MP3 (fallback an toàn nếu lỗi mạng)
    BE-->>FE: Audio Stream + Headers (X-AI-Response-Text, X-Interview-Analysis, X-Interview-Usage)
    FE-->>Candidate: Phát giọng nói HR + hiển thị Live Cues & AI Provider Badge
```

---

## 🚀 Chạy nhanh trên máy local

### Cách 1: Chạy trực tiếp (Không cần cài MySQL — tự động dùng SQLite + Seed dữ liệu mẫu)

```bash
# 1. Clone dự án
git clone https://github.com/thanhheo7749-ui/SpeakCV.git
cd SpeakCV

# 2. Tạo file biến môi trường (tùy chọn — có thể chạy ngay bằng Demo AI không cần key)
cp .env.example .env

# 3. Khởi động Backend (http://localhost:8000)
cd src/backend
pip install -r requirements.txt
python run_backend.py

# 4. Mở terminal mới và khởi động Frontend (http://localhost:3000)
cd src/frontend
npm ci
npm run dev
```

Mở trình duyệt tại **`http://localhost:3000`** → bấm **“Dùng thử tài khoản Demo”** để đăng nhập 1 chạm!
- **Demo Candidate:** `demo@speakcv.app` / `Demo1234!` (có sẵn gói Pro, Master CV và 3 buổi phỏng vấn mẫu)
- **API Docs (Swagger):** `http://localhost:8000/docs`
- **Health Check:** `http://localhost:8000/health`

### Cách 2: Chạy bằng Docker Compose (Full Stack + MySQL 8)

```bash
cp .env.example .env
# Cập nhật SECRET_KEY và MYSQL_ROOT_PASSWORD trong .env
docker compose up -d --build
```

---

## ☁️ Triển khai bản Live Demo 0đ (Vercel + Render)

Repo đã tích hợp sẵn [`render.yaml`](./render.yaml) và [`src/frontend/vercel.json`](./src/frontend/vercel.json) để đẩy online miễn phí trong vài phút:

### Bước 1: Deploy Backend + PostgreSQL lên Render (0đ)
1. Truy cập [Render Dashboard](https://dashboard.render.com/) → **New +** → **Blueprint**.
2. Chọn repository `SpeakCV` của bạn — Render sẽ tự đọc [`render.yaml`](./render.yaml) để tạo dịch vụ **`speakcv-backend`** và database **`speakcv-db`** (PostgreSQL miễn phí).
3. Nhập biến môi trường (tùy chọn):
   - `GEMINI_API_KEY`: Lấy miễn phí tại [Google AI Studio](https://aistudio.google.com/apikey)
   - `GROQ_API_KEY`: Lấy miễn phí tại [Groq Console](https://console.groq.com/keys) (cho nhận diện giọng nói Whisper)
   - Giữ `AI_DEMO_FALLBACK=1` để ứng dụng vẫn chạy mượt ngay cả khi chưa nhập key hoặc hết hạn mức miễn phí.
4. Copy URL backend sau khi deploy (ví dụ `https://speakcv-backend.onrender.com`) và kiểm tra `/health`.

### Bước 2: Deploy Frontend lên Vercel (0đ)
1. Truy cập [Vercel](https://vercel.com/new) → **Import** repository `SpeakCV`.
2. Thiết lập **Root Directory** = `src/frontend`.
3. Thêm biến môi trường:
   - `NEXT_PUBLIC_API_URL` = `https://speakcv-backend.onrender.com` (URL backend từ Bước 1, không có dấu `/` cuối)
   - `NEXT_PUBLIC_GOOGLE_CLIENT_ID` = *(để trống nếu chưa dùng Google OAuth — nút Google sẽ tự ẩn gọn gàng)*
4. Bấm **Deploy** → copy URL Vercel (ví dụ `https://speakcv.vercel.app`).

### Bước 3: Cập nhật CORS trên Render
- Quay lại Render → `speakcv-backend` → **Environment** → cập nhật `ALLOWED_ORIGINS=https://speakcv.vercel.app,http://localhost:3000` và lưu để tự redeploy.

---

## ⚙️ Biến môi trường chính

Xem đầy đủ tại [`.env.example`](./.env.example).

| Biến | Mặc định | Mô tả |
| :--- | :--- | :--- |
| `ENVIRONMENT` | `development` | Đặt `production` khi deploy (bắt buộc `SECRET_KEY` mạnh ≥ 24 ký tự) |
| `SECRET_KEY` | *(dev only)* | Khóa ký JWT (tự sinh bằng `generateValue` trên Render) |
| `DATABASE_URL` | `sqlite:///./speakcv.db` | Hỗ trợ SQLite, MySQL (`mysql+pymysql://`), PostgreSQL (`postgresql+psycopg2://`) |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | Danh sách domain frontend được phép gọi API (phân tách bởi dấu phẩy) |
| `GEMINI_API_KEY` | *(trống)* | API key chính cho Google Gemini (miễn phí tại AI Studio) |
| `OPENAI_API_KEY` | *(trống)* | API key dự phòng OpenAI-compatible (tùy chọn) |
| `GROQ_API_KEY` | *(trống)* | API key Groq Whisper Speech-to-Text (tùy chọn) |
| `AI_DEMO_FALLBACK` | `1` | Tự chuyển sang Demo AI song ngữ khi thiếu key / hết quota |
| `ENABLE_DEMO_MODE` | `true` | Tự seed tài khoản demo, JD mẫu và câu hỏi doanh nghiệp |
| `ENABLE_DEMO_UPGRADE` | `true` | Bật nâng cấp Pro giả lập (Demo Sandbox 0đ) cho người test |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | URL backend dùng bởi Frontend Next.js |

---

## 🧪 Kiểm thử & CI/CD

GitHub Actions ([`.github/workflows/ci.yml`](./.github/workflows/ci.yml)) tự động chạy trên mỗi lần push/PR:
- **Backend (`pytest`):** Kiểm thử healthcheck, startup seeding, bảo mật REST/WebSocket IDOR, rate limiter, production `SECRET_KEY` guard, CORS Level-5 headers, Master CV parsing, Demo AI fallback và report builder.
- **Frontend (`next build`):** Kiểm tra TypeScript strict build và tạo bundle production.

```bash
# Chạy kiểm thử backend
cd src/backend && python -m pytest -v

# Kiểm tra build frontend
cd src/frontend && npm run build
```

---

## 📁 Cấu trúc thư mục

```text
SpeakCV/
├── .github/workflows/ci.yml     # GitHub Actions CI (Backend Pytest + Frontend Build)
├── docs/
│   ├── images/                  # Ảnh giao diện thực tế dùng cho README
│   ├── design-system/           # Design tokens & UI changelog
│   └── superpowers/             # Design specs & implementation plans
├── sample_cvs/                  # Bộ CV mẫu dùng để test tải lên
├── src/
│   ├── backend/                 # FastAPI API, Level-5 Interview Engine, AI Gateway, Pytest
│   └── frontend/                # Next.js 16 App Router, i18n (VI/EN), Theme, Modals, Charts
├── docker-compose.yml           # Full-stack Docker (MySQL 8 + FastAPI + Next.js)
├── render.yaml                  # 1-Click Render Blueprint (Backend + PostgreSQL)
├── Makefile                     # Lệnh tiện ích dev / test / build / docker
└── .env.example                 # Mẫu cấu hình môi trường chuẩn
```

---

## 📄 Giấy phép

Dự án được phát hành theo giấy phép [MIT License](./LICENSE).
