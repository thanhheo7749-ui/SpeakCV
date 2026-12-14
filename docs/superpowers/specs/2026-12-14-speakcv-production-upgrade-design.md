# SpeakCV Production-Ready Upgrade Design Spec

**Date:** 2026-12-14
**Status:** Approved
**Approach:** Option A — Full Production-Ready Refactor + Multi-DB + Lightweight Bilingual i18n + Demo Resilience + Free Cloud Deployment

## 1. Objectives & Global Constraints

Turn SpeakCV from a local/student prototype into a secure, reliable, bilingual (VI/EN), publicly testable SaaS platform ready for 0-cost cloud hosting (Vercel + Render/Koyeb + Free Cloud DB) and GitHub portfolio showcase.

### Global Constraints
- **Git History Safety:** Remove sensitive/junk tracked files (`backups/*.sql`, `.claude/`, `.agent/`, duplicated favicons, starter SVGs) in a clean new commit without rewriting git history.
- **Zero-Cost Cloud Stack:** Frontend targets Vercel (`src/frontend`), Backend targets Render/Koyeb (`src/backend`), Database supports MySQL, PostgreSQL, and SQLite via `DATABASE_URL` with `pool_pre_ping=True`.
- **Python Compatibility:** Backend must work cleanly on Python 3.10 through 3.14 without deprecated C-extension SDK failures (`google-generativeai` replaced by direct Gemini REST v1beta client; `PyPDF2` removed in favor of `pdfplumber`).
- **Demo Resilience:** When `AI_DEMO_FALLBACK=1` and live AI keys are absent or exhausted, the backend serves realistic context-aware bilingual (VI/EN) Demo AI responses tagged with `provider: "demo"`.
- **Demo Tester Experience:** When `ENABLE_DEMO_MODE=true` and `ENABLE_DEMO_UPGRADE=true`, fresh databases seed a Demo Candidate account (`demo@speakcv.app` / `Demo1234!`), realistic JD templates, approved Company Questions, and sample interview history; testers can 1-click Demo Login and test Pro features via clearly labeled Demo Sandbox upgrade.
- **Bilingual UI (VI / EN):** Client-side `LanguageContext` persisted in `localStorage` with instant VI/EN toggle across core pages without changing URL paths.
- **Visual Documentation:** `README.md` must include Mermaid architecture & flow diagrams plus real captured UI screenshots stored under `docs/images/`.

---

## 2. Subsystem 1: Repo Hygiene, Environment & Security Hardening

### 2.1 Repository Cleanup
- Remove tracked `backups/speakcv_20260512_105322.sql`, `backups/speakcv_20260512_110637.sql`, `.claude/`, `.agent/`, `src/frontend/app/_favicon/`, and unused Next.js starter SVGs (`src/frontend/public/{file,globe,next,vercel,window}.svg`).
- Update `.gitignore` to ignore `backups/`, `.claude/`, `.agent/`, `*.db`, `*.sqlite3`, `temp_*`.
- Unify `.env.example` at repo root with clear sections (App/Security, Database, AI Providers, Demo Mode, Google OAuth, VNPay, Admin Seed) and keep `src/backend/.env.example` synchronized.
- Remove hardcoded DB passwords (`thanhhoang@123`, `123`) and local Windows paths from `Makefile` and `docker-compose.yml`. Add MySQL `healthcheck`, `depends_on: condition: service_healthy`, and consistent `NEXT_PUBLIC_GOOGLE_CLIENT_ID` in `docker-compose.yml`.

### 2.2 Centralized Settings & Startup Safety (`src/backend/app/core/config.py`)
- Load repo root `.env` (`Path(__file__).resolve().parents[4] / ".env"`) first, then `src/backend/.env` (`override=True`) at module import time **before** database/routers initialize.
- Settings fields:
  - `ENVIRONMENT` (`development` | `production`, default `development`)
  - `SECRET_KEY` (validated: raises `RuntimeError` in `production` if missing or set to default/weak placeholder)
  - `JWT_ALGORITHM` (`HS256`), `ACCESS_TOKEN_EXPIRE_MINUTES` (`1440`)
  - `DATABASE_URL` (defaults to `sqlite:///./speakcv.db` when unset in dev; normalizes `postgres://` to `postgresql+psycopg2://`)
  - `ALLOWED_ORIGINS` (comma-separated origins, default includes `http://localhost:3000`, `http://127.0.0.1:3000`, `http://localhost:8000`, `http://127.0.0.1:8000`)
  - `ENABLE_DEMO_MODE` (`true`), `ENABLE_DEMO_UPGRADE` (`true`), `AI_DEMO_FALLBACK` (`true`)
  - `DEMO_USER_EMAIL` (`demo@speakcv.app`), `DEMO_USER_PASSWORD` (`Demo1234!`)
  - `ADMIN_EMAIL` (`admin@speakcv.app`), `ADMIN_PASSWORD` (`Admin1234!`), `RESET_ADMIN_ON_STARTUP` (`false`)
  - `MAX_UPLOAD_SIZE_MB` (`10`)
- Add `GET /health` returning `{ status, db, ai_provider, demo_mode, demo_upgrade_enabled, version }`.

### 2.3 Security Fixes
- **Support Auth & WebSocket (`src/backend/app/routers/support.py`):**
  - Require JWT (`Depends(get_current_user)`) on all REST endpoints:
    - `/api/support/active-chats`, `/api/support/messages/{user_id}/admin-read`: admin only (`403` otherwise).
    - `/api/support/messages/{user_id}`, `/api/support/messages/{user_id}/read`, `/api/support/quota/{user_id}`, `/api/support/unread-count/{user_id}`: `current_user.id == user_id or current_user.role == "admin"` (`403` otherwise).
  - Require `?token=<jwt>` on WebSocket `/api/support/ws/{client_id}`: verify JWT & user lookup before `websocket.accept()`; reject (`4401`/`4403`) if unauthenticated, if `client_id == "admin"` and user is not admin, or if numeric `client_id != user.id`.
- **AI Rate Limiting & Upload Guard (`src/backend/app/core/rate_limit.py`):**
  - In-memory sliding window limiter keyed by `user:<id>` or `ip:<client_ip>` (respecting `X-Forwarded-For`).
  - Applied to `/api/chat`, `/api/transcribe`, `/api/hint`, `/api/generate-cv`, `/api/review-cv`, `/api/cv/upload-makeover`, `/api/cv/tailor`, `/api/cv/parse-master-cv`, `/api/jobs/match`.
  - Enforce 10MB max upload file size on CV & audio upload routes.
- **Safe Temp File Handling (`src/backend/app/routers/interview.py`):**
  - Replace `temp_{file.filename}` with `tempfile.NamedTemporaryFile(suffix=".webm", delete=False)` wrapped in `try/finally` removal.
- **Demo Upgrade Guard (`payment.py` & `profile.py`):**
  - Gate `/api/payment/instant-upgrade` and `/api/upgrade-pro` behind `settings.ENABLE_DEMO_UPGRADE` (`403` when disabled) and make credit allocation idempotent (`max(user.credits, 10000)` rather than unbounded `+= 10000`).

---

## 3. Subsystem 2: Backend Core Fixes, Multi-DB & Resilient AI Engine

### 3.1 Clean Pydantic Schemas (`src/backend/app/models.py`)
- Remove ~2,400 lines of unused/duplicated schema definitions and duplicate blocks after line 2500.
- Migrate deprecated `class Config: orm_mode = True` / `from_attributes = True` to Pydantic v2 `model_config = ConfigDict(from_attributes=True)`.
- Update `CVParseMasterCVRequest` to accept `cv_text` OR `raw_text` seamlessly.

### 3.2 Multi-DB & Startup Seeding (`database.py`, `main.py`, `admin.py`, `seed.py`)
- Configure `create_engine` with `connect_args={"check_same_thread": False}` for SQLite and `pool_pre_ping=True, pool_recycle=300` for MySQL/PostgreSQL.
- Run `Base.metadata.create_all(bind=engine)` inside FastAPI `lifespan` (never at import time).
- Fix PostgreSQL strict `GROUP BY` in `src/backend/app/routers/admin.py` (`/api/admin/dashboard`).
- Create `src/backend/app/database/seed.py` called in `lifespan` to idempotently seed:
  - Admin user (only create if absent; only reset password if `RESET_ADMIN_ON_STARTUP=true`).
  - Demo candidate (`demo@speakcv.app`) with pre-populated Master CV, 2 realistic experiences, and 3 sample interview histories (when `ENABLE_DEMO_MODE=true`).
  - Default JD templates (Frontend React/Next.js, Backend Python/FastAPI, Fullstack Engineer, Product Manager) if `jd_templates` is empty.
  - Curated approved Company Questions (VNG, FPT Software, Shopee, Grab, Momo, Viettel) if `company_questions` is empty.

### 3.3 Core Feature Bugfixes
- **Unified Port:** Default `run_backend.py` to port `8000` (honoring `PORT` env var).
- **CORS Headers:** Expose `["X-AI-Response-Text", "X-Interview-Trace-Id", "X-Interview-Analysis", "X-Interview-Usage"]`.
- **Authenticated Chat:** Frontend `chatWithAI` attaches `Authorization: Bearer <token>` when present and preserves HTTP status + backend `detail` message so `useChat.ts` cleanly handles `429` / `403` / `401`.
- **Master CV Parsing (`/api/cv/parse-master-cv`):** If input is already valid JSON, validate directly; if plain text extracted from PDF/DOCX, invoke AI (`CV_JSON_SYSTEM_PROMPT` with JSON mode) to parse into `CVMakeoverData`.
- **TTS Resilience (`/api/chat`):** If `edge-tts` fails, still return the full `encoded_ai_text`, `encoded_trace_id`, `encoded_analysis`, and `encoded_usage` headers with an empty audio stream rather than overwriting the AI reply with `"Audio error."`.

### 3.4 Modern Gemini REST Client + Demo AI Fallback (`ai_service.py`, `services/demo_ai.py`)
- Replace deprecated `google-generativeai` SDK with direct `requests` calls to Gemini REST v1beta (`generateContent` and `streamGenerateContent?alt=sse`) — zero C-extension issues on Python 3.10–3.14, supporting `system_instruction`, `temperature`, `maxOutputTokens`, and `responseMimeType: "application/json"`.
- Track actual executed provider (`gemini` | `openai` | `demo`) in `call_ai_chat_with_meta`.
- Implement `src/backend/app/services/demo_ai.py` returning realistic context-aware Vietnamese/English responses for interview chat, hints, ATS CV review (streaming), CV makeover JSON, CV tailoring JSON, CV HTML generation, job matching, and interview final reports when live API keys are missing or rate-limited (`AI_DEMO_FALLBACK=1`).

---

## 4. Subsystem 3: Frontend UX/UI, Bilingual VI/EN & Demo Tester Flow

### 4.1 Theme & Typography Fixes
- Fix `ThemeContext.tsx` to immediately sync `document.documentElement.setAttribute("data-theme", activeTheme)` on mount (default `"dark"`) and add an inline boot script in `layout.tsx` to prevent flash of wrong theme.
- Update `globals.css` `body` font-family to `var(--font-be-vietnam-pro), system-ui, sans-serif`.
- Fix light/dark contrast across `LandingPage`, `PricingSection`, `SetupForm`, `Sidebar`, `DashboardPage`, `QuestionsPage`, `LoginPage`, `RegisterPage`, `CheckoutModal`, and `SupportChatWidget` (explicit `text-white` on colored primary CTA buttons; theme tokens for surfaces and text).

### 4.2 Bilingual i18n (`context/LanguageContext.tsx`, `locales/vi.ts`, `locales/en.ts`)
- Lightweight type-safe translation context (`lang: "vi" | "en"`, `setLang`, `t(key)`), persisted to `localStorage("speakcv_lang")` (default `"vi"`), updating `document.documentElement.lang`.
- Compact `ThemeAndLangControls` component (`VI | EN` pill + `Sun/Moon` toggle) placed consistently in Landing Navbar, Auth pages, Interview Room, Dashboard, Profile, and Questions headers.

### 4.3 UX Polish & 1-Click Demo Tester Mode
- Migrate auth storage from `sessionStorage` to `localStorage` (with backward-compatible read & clean logout purge + JWT expiration check) so opening a new tab keeps the user logged in.
- Remove all native `alert()`, `confirm()`, and `window.location.reload()` calls in `profile/page.tsx`, `CheckoutModal.tsx`, and `Sidebar.tsx`, replacing them with `react-hot-toast` and inline confirmation controls.
- Hide Google OAuth button cleanly when `NEXT_PUBLIC_GOOGLE_CLIENT_ID` is empty or placeholder.
- Add **1-Click Demo Login** (`demo@speakcv.app`) button on `/login` with clear credentials hint, **Sample JD Quick-Fill chips** on Interview `SetupForm`, **Demo Sandbox** badge on `CheckoutModal`, and live **AI Provider badge** (`Gemini` / `OpenAI` / `Demo AI`) in the Interview Room.
- Update `SupportChatWidget.tsx` & `Admin/SupportTab.tsx` to authenticate all REST & WebSocket calls with JWT.

---

## 5. Subsystem 4: Verification, Free Cloud Deployment, CI/CD & Visual README

- **Backend Tests (`pytest`):** Existing tests + new security/core tests (`test_security_and_health.py`, `test_demo_ai_and_cv.py`) verified passing with 0 errors.
- **Frontend Verification:** `npm ci`, `npm run lint`, `npm run build` verified passing with exit code 0.
- **Live E2E Browser Testing & Screenshot Capture:** Boot both Backend (SQLite + Demo AI / live key) and Frontend locally, interactively test all flows in Chrome (Landing VI/EN + Dark/Light, Demo Login, Interview Room + Level-5 PlannerSignals + Report, CV Tools, Dashboard, Question Bank, Support Chat, Admin), and capture clean screenshots into `docs/images/`.
- **Deployment & CI Files:**
  - `render.yaml` (Backend web service blueprint + free Postgres option)
  - `vercel.json` (Frontend Next.js deployment config & security headers)
  - `.github/workflows/ci.yml` (Backend pytest + Frontend lint & production build)
- **Professional `README.md`:** Mermaid system architecture + interview pipeline diagrams, embedded real UI screenshots (`docs/images/*.png`), live demo guide, env table, quick start (Local / Docker / Vercel + Render 0-cost deploy).
