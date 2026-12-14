# SpeakCV Production-Ready Upgrade Implementation Plan

> **For agentic workers:** Execute tasks sequentially, verifying each task with tests/commands before committing. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade SpeakCV into a secure, clean, bilingual (VI/EN), fully tested SaaS application with 1-click demo mode, free cloud deployment configs (Vercel + Render), CI/CD, and a visual README with Mermaid diagrams and live screenshots.

**Architecture:** Clean repository and harden FastAPI security first, refactor backend config/DB/AI engine for Python 3.10–3.14 & Multi-DB resilience with Demo AI fallback, then upgrade Next.js frontend UX/theme/bilingual i18n/demo tester flows, followed by live E2E browser testing, screenshot capture, deployment configs, and README overhaul.

**Tech Stack:** FastAPI, SQLAlchemy (SQLite/MySQL/PostgreSQL), Pydantic v2, Gemini REST v1beta + OpenAI fallback + Demo AI, Next.js 16, React 19, Tailwind CSS, TypeScript, GitHub Actions, Vercel, Render.

**Spec:** `docs/superpowers/specs/2026-12-14-speakcv-production-upgrade-design.md`

## Global Constraints
- Preserve git history (no force-push history rewrite); delete junk/sensitive files in clean commits.
- Backend must pass `pytest` on Python 3.14 without needing a local MySQL daemon.
- Frontend must pass `npm run lint` and `npm run build` with 0 errors.
- No hardcoded passwords or placeholder secrets allowed in production mode.
- Both Dark and Light themes and both VI and EN languages must work cleanly across core pages.
- README must contain Mermaid architecture diagrams and real UI screenshots in `docs/images/`.

---

### Task 1: Repository Hygiene & Infrastructure Config Cleanup
**Files:**
- Delete from git: `backups/speakcv_20260512_105322.sql`, `backups/speakcv_20260512_110637.sql`, `.claude/`, `.agent/`, `src/frontend/app/_favicon/`, `src/frontend/public/{file,globe,next,vercel,window}.svg`
- Modify: `.gitignore`, `.env.example`, `src/backend/.env.example`, `docker-compose.yml`, `Makefile`, `src/backend/Dockerfile`
- [ ] Remove tracked backups, worktrees, agent folders, duplicated favicons, and starter SVGs
- [ ] Update `.gitignore` to prevent re-committing secrets, backups, SQLite DBs, and tool dirs
- [ ] Standardize `.env.example`, `docker-compose.yml`, `Makefile`, and production `Dockerfile`

### Task 2: Centralized Backend Config, Multi-DB, Seeding & Security Hardening
**Files:**
- Create: `src/backend/app/core/rate_limit.py`, `src/backend/app/database/seed.py`
- Modify: `src/backend/app/core/config.py`, `src/backend/app/auth/security.py`, `src/backend/app/database/database.py`, `src/backend/app/main.py`, `src/backend/app/models.py`, `src/backend/app/routers/support.py`, `src/backend/app/routers/payment.py`, `src/backend/app/routers/profile.py`, `src/backend/app/routers/admin.py`, `src/backend/run_backend.py`, `src/backend/requirements.txt`
- [ ] Implement root-first `.env` loading and production `SECRET_KEY` guard in `config.py`
- [ ] Add Multi-DB support (SQLite/MySQL/PostgreSQL) + `pool_pre_ping` in `database.py` and move `create_all` + seeding into `main.py` lifespan
- [ ] Clean `models.py` (remove ~2,400 duplicated/unused lines, Pydantic v2 `ConfigDict`, `CVParseMasterCVRequest` dual field support)
- [ ] Secure `support.py` (JWT auth on all REST routes + WS `?token=` verification)
- [ ] Implement sliding-window rate limiter + upload size validation and apply across AI/upload routes
- [ ] Gate demo upgrades in `payment.py` & `profile.py` with `ENABLE_DEMO_UPGRADE` and idempotent credits
- [ ] Fix PostgreSQL `GROUP BY` in `admin.py`, add `/health` endpoint, expose all 4 Level-5 CORS headers, unify port `8000`

### Task 3: Resilient AI Engine (Gemini REST v1beta + Demo AI Fallback) & Core Route Bugfixes
**Files:**
- Create: `src/backend/app/services/demo_ai.py`
- Modify: `src/backend/app/ai_service.py`, `src/backend/app/routers/interview.py`, `src/backend/app/routers/cv.py`, `src/backend/app/routers/jobs.py`, `src/backend/app/utils/__init__.py`
- [ ] Replace deprecated `google-generativeai` with Gemini REST v1beta (chat + streaming + JSON mode)
- [ ] Build `demo_ai.py` bilingual (VI/EN) Demo Fallback provider and track real provider in `call_ai_chat_with_meta`
- [ ] Fix `/api/transcribe` temp file handling (`NamedTemporaryFile` + `try/finally`), file size guard, and rate limit
- [ ] Fix `/api/chat` TTS error handling so `X-AI-Response-Text` and Level-5 analysis headers are never overwritten
- [ ] Fix `/api/cv/parse-master-cv` to invoke AI parsing when given plain extracted CV text
- [ ] Replace deprecated `PyPDF2` in `app/utils/__init__.py` with `pdfplumber`

### Task 4: Backend Test Suite (TDD & Full Regression)
**Files:**
- Create: `src/backend/tests/test_security_and_health.py`, `src/backend/tests/test_demo_ai_and_cv.py`
- Modify: `src/backend/tests/conftest.py`
- [ ] Add tests for `/health`, support REST/WS IDOR & auth rejection, rate limiter, demo upgrade guard, CORS exposed headers, `parse-master-cv` plain-text + JSON, and Demo AI fallback
- [ ] Run full `python -m pytest -v` and confirm 100% pass with 0 errors

### Task 5: Frontend Theme, Typography, Bilingual i18n (VI/EN) & Auth/API Fixes
**Files:**
- Create: `src/frontend/context/LanguageContext.tsx`, `src/frontend/locales/vi.ts`, `src/frontend/locales/en.ts`, `src/frontend/components/Common/ThemeLangControls.tsx`
- Modify: `src/frontend/app/layout.tsx`, `src/frontend/components/css/globals.css`, `src/frontend/context/ThemeContext.tsx`, `src/frontend/context/AuthContext.tsx`, `src/frontend/context/SubscriptionContext.tsx`, `src/frontend/services/api.ts`, `src/frontend/hooks/useChat.ts`
- [ ] Fix `ThemeContext` initial `data-theme` sync + anti-FOUC script and `Be_Vietnam_Pro` font rule
- [ ] Build `LanguageContext` + `vi.ts`/`en.ts` + `ThemeLangControls` component
- [ ] Fix `AuthContext` to use `localStorage` with JWT expiry check and safe logout cleanup
- [ ] Fix `services/api.ts` (`chatWithAI` auth header + error status preservation, `parseMasterCV` payload, shared `getAuthToken()`) and `useChat.ts` dead-code error handling
- [ ] Conditionally load/display Google OAuth only when valid `NEXT_PUBLIC_GOOGLE_CLIENT_ID` is configured

### Task 6: Frontend Pages & Components UX Polish + 1-Click Demo Tester Mode
**Files:**
- Modify: `src/frontend/app/page.tsx`, `src/frontend/components/Landing/PricingSection.tsx`, `src/frontend/app/login/page.tsx`, `src/frontend/app/register/page.tsx`, `src/frontend/components/Interview/SetupForm.tsx`, `src/frontend/components/Interview/InterviewLayout.tsx`, `src/frontend/components/Interview/Sidebar.tsx`, `src/frontend/app/interview/page.tsx`, `src/frontend/app/dashboard/page.tsx`, `src/frontend/app/profile/page.tsx`, `src/frontend/app/questions/page.tsx`, `src/frontend/components/Modals/CheckoutModal.tsx`, `src/frontend/components/SupportChatWidget.tsx`, `src/frontend/components/Admin/SupportTab.tsx`
- [ ] Apply bilingual `t(...)`, consistent theme classes, and `ThemeLangControls` across Landing, Pricing, Login, Register, Interview, Dashboard, Profile, Questions
- [ ] Add 1-Click Demo Login on `/login`, Sample JD preset buttons on `SetupForm`, AI Provider badge (`Gemini`/`OpenAI`/`Demo AI`) in Interview Room, Demo Sandbox badge on `CheckoutModal`
- [ ] Replace all native `alert()`/`confirm()`/`window.location.reload()` with `react-hot-toast` and inline confirmation UI
- [ ] Pass JWT tokens to all `SupportChatWidget` & `SupportTab` REST and WebSocket calls
- [ ] Run `npm install`, `npm run lint`, and `npm run build` — verify 0 errors

### Task 7: Live E2E Browser Testing & Screenshot Capture
**Files:**
- Create: `docs/images/landing-dark.png`, `docs/images/interview-room.png`, `docs/images/dashboard-analytics.png`, `docs/images/cv-profile.png`, `docs/images/question-bank.png`
- [ ] Boot local Backend (`uvicorn`, port 8000, SQLite seeded) and Frontend (`next start`, port 3000)
- [ ] Test every flow in live browser: Landing (VI/EN + Dark/Light), 1-Click Demo Login, Interview AI + Level-5 analysis + Hint + Report, Profile Master CV Parse, Dashboard Charts, Question Bank, Support Chat, Checkout Demo Pro
- [ ] Capture crisp 1440×900 screenshots into `docs/images/` and visually inspect them

### Task 8: Cloud Deploy Configs, GitHub Actions CI & Visual README + Push
**Files:**
- Create: `render.yaml`, `vercel.json`, `.github/workflows/ci.yml`
- Modify: `README.md`
- [ ] Add `render.yaml`, `vercel.json`, and `.github/workflows/ci.yml`
- [ ] Rewrite `README.md` with badges, Mermaid system architecture + interview pipeline diagrams, live UI screenshot showcase, quick start, env table, and 0-cost Vercel + Render deploy guide
- [ ] Run full final verification (`pytest`, `npm run lint`, `npm run build`, `git status`), commit cleanly, and report push/deploy readiness
