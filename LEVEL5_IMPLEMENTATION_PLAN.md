# SpeakCV Level 5 Implementation Plan (AI Hybrid Architecture)

## 1) Mục tiêu triển khai
Đưa SpeakCV từ kiến trúc chủ yếu dựa LLM API lên kiến trúc hybrid production-ready:
- LLM cho reasoning/generation.
- Model chuyên biệt cho tác vụ hẹp (ASR, prosody scoring, graph reasoning, classifier).
- Có đo lường chất lượng + chi phí + độ trễ theo từng model.

Mục tiêu định lượng sau 8-12 tuần:
- Giảm 35-50% chi phí AI/session.
- P95 latency chat < 2.5s, voice turn < 4s.
- Tăng chất lượng match CV-job (precision@5) tối thiểu +20% so baseline.
- Có ít nhất 2 model chuyên biệt chạy production qua feature flag.

---

## 2) Kiến trúc đích

### 2.1 Thành phần chính
1. `Orchestrator` (backend): route request theo mode/use-case.
2. `LLM Service` (đang có): reasoning/synthesis.
3. `ASR + Transcript Quality` service:
   - Whisper (hoặc Groq Whisper API).
   - Transcript confidence + quality heuristic.
4. `Prosody Scoring` service (model nhỏ):
   - Pace, pause ratio, filler density, energy/confidence score.
5. `Skill Graph Reasoner` service:
   - Graph scoring v1 (rule/heuristic) -> GNN v2.
6. `CV Inflation Classifier` service:
   - LightGBM/XGBoost v1, có thể nâng cấp LoRA/SLM sau.
7. `Observability`:
   - AI_USAGE + model_usage + decision_trace + offline eval reports.

### 2.2 Luồng Interview (Hybrid)
1. Mic input -> ASR transcript.
2. Transcript quality check (EN/VI).
3. Prosody model chấm điểm giọng nói.
4. LLM tạo feedback + follow-up question có condition từ prosody.
5. Log đầy đủ usage theo từng step.

### 2.3 Luồng CV Matcher (Hybrid)
1. LLM extract skill/entity từ CV + JD.
2. Skill Graph scoring (prerequisite-aware).
3. Inflation classifier phát hiện tín hiệu overclaim.
4. LLM tạo giải thích kết quả (explainability layer).

---

## 3) Thay đổi cụ thể theo codebase hiện tại

## 3.1 Backend (FastAPI)

### File/module mới
- `src/backend/app/services/orchestrator.py`
  - Chịu trách nhiệm route pipeline theo mode: `interview`, `cv_match`, `onboarding`.
- `src/backend/app/services/asr_service.py`
  - Chuẩn hóa ASR call + transcript quality scoring.
- `src/backend/app/services/prosody_service.py`
  - Tính feature âm thanh + inference model prosody.
- `src/backend/app/services/skill_graph_service.py`
  - Score skill graph v1 (không cần GNN ngay).
- `src/backend/app/services/inflation_classifier.py`
  - Inference classifier từ feature CV.
- `src/backend/app/services/ai_observability.py`
  - Emit sự kiện chuẩn: `ai.route`, `ai.model_call`, `ai.score`, `ai.error`.

### File cần refactor
- `src/backend/app/ai_service.py`
  - Giữ vai trò LLM provider layer + model routing + fallback.
  - Thêm structured return: content + usage + provider + model.
- `src/backend/app/routers/interview.py`
  - Route qua `orchestrator` thay vì gọi trực tiếp `call_ai_chat` ở nhiều nơi.
- `src/backend/app/routers/cv.py`
  - Ghép skill graph + classifier trước khi generate explanation.
- `src/backend/app/routers/admin.py`
  - Thêm API cho metric hybrid: per-model cost/latency/success.

### Model/request schema cập nhật
- `src/backend/app/models.py`
  - Thêm fields:
    - `lang`, `audio_meta`, `transcript_confidence`, `prosody_features`.
    - `pipeline_version`, `decision_trace_id`.

---

## 3.2 Frontend

### File/module mới
- `src/frontend/components/Interview/SignalCards.tsx`
  - Hiển thị prosody score: pace/confidence/clarity.
- `src/frontend/components/Admin/AIHybridTab.tsx`
  - Dashboard model mix + cost + latency + success-rate.

### File cần update
- `src/frontend/hooks/useChat.ts`
  - Gửi thêm metadata giọng nói/audio duration/lang.
- `src/frontend/services/api.ts`
  - Kiểu dữ liệu response mới có `analysis` block.
- `src/frontend/app/admin/page.tsx`
  - Add tab “AI Hybrid”.

---

## 3.3 Infra / Config

### `.env.example` bổ sung
- `AI_ORCHESTRATOR_ENABLED=1`
- `AI_PROSODY_ENABLED=1`
- `AI_SKILL_GRAPH_ENABLED=1`
- `AI_INFLATION_CLASSIFIER_ENABLED=1`
- `ASR_PROVIDER=groq_whisper`
- `ASR_MIN_CONFIDENCE=0.65`
- `PROSODY_MODEL_PATH=/models/prosody-v1.onnx`
- `CLASSIFIER_MODEL_PATH=/models/cv-inflation-v1.pkl`
- `GRAPH_SCORER_VERSION=v1`

### `docker-compose.yml`
- Mount `./src/backend/models:/models` cho backend.
- (Optional) service riêng `ml-inference` nếu muốn tách CPU workload.

---

## 4) Lộ trình triển khai theo sprint

## Sprint 1 (Tuần 1-2): Hybrid Interview MVP
1. Tạo `orchestrator.py`, `asr_service.py`, `prosody_service.py` (stub + heuristic score).
2. Refactor `/api/chat` interview dùng orchestrator.
3. Emit log chuẩn cho từng bước pipeline.
4. Frontend hiển thị SignalCards cơ bản.

**Definition of done:**
- Interview response có block `analysis.prosody`.
- Admin xem được cost/latency theo provider/model.

## Sprint 2 (Tuần 3-4): CV Hybrid MVP
1. Skill graph scorer v1 (rule + weighted edges).
2. CV inflation classifier v1 (baseline model).
3. Tích hợp vào `cv.py` và response explanation.
4. Tạo bộ eval offline cho CV matching.

**Definition of done:**
- API CV trả `match_score`, `inflation_risk`, `explanation`.
- Có report precision@5 so với baseline.

## Sprint 3 (Tuần 5-6): Quality & Guardrails
1. Feature flags cho từng thành phần hybrid.
2. Retry/fallback rõ ràng khi model chuyên biệt fail.
3. Transcript confirmation UX khi confidence thấp.
4. A/B test 10% traffic hybrid.

**Definition of done:**
- Error budget được kiểm soát, không vỡ UX khi model fail.

## Sprint 4 (Tuần 7-8): Optimization & Scale
1. Cache + batching cho step non-realtime.
2. Async queue cho scoring nặng.
3. Drift monitoring + daily report script.
4. Rollout 30% -> 100% nếu đạt KPI.

**Definition of done:**
- Giảm cost rõ rệt, đạt mục tiêu latency và quality.

---

## 5) API Contract đề xuất

## 5.1 `POST /api/chat` (interview)
Response thêm:
- `ai_response: string`
- `analysis: {`
  - `transcript_confidence: number`
  - `prosody: { pace_wpm, pause_ratio, filler_rate, confidence_score }`
  - `pipeline: { version, route, models_used[] }`
- `usage: { total_tokens_est, provider_calls, cache_hit }`

## 5.2 `POST /api/cv/match`
Response thêm:
- `scores: { semantic_score, graph_score, final_score }`
- `inflation_risk: { label, probability, signals[] }`
- `skill_gaps: string[]`
- `reasoning: string`

---

## 6) Data + Eval

## 6.1 Logging schema tối thiểu
Mỗi lượt inference lưu:
- `request_id`, `user_id_hash`, `pipeline`, `step`, `model`, `provider`
- `latency_ms`, `status`, `cost_est`, `input_tokens_est`, `output_tokens_est`
- `quality_signal` (confidence, heuristic flags)

## 6.2 Bộ eval
- Interview eval set: 200 câu trả lời EN/VI (nhiều accent).
- CV eval set: 300 cặp CV-JD có nhãn recruiter.
- Chạy nightly eval, ghi report vào `src/backend/reports/`.

---

## 7) Rủi ro và kiểm soát
1. API quota fail: bắt buộc fallback chain + cooldown provider.
2. Sai transcript accent: transcript confirm + re-transcribe 1 lần.
3. Model drift: monitor score distribution theo tuần.
4. Vận hành phức tạp: bật từng feature flag theo giai đoạn.

---

## 8) Việc làm ngay (tuần này)
1. Refactor `interview.py` qua orchestrator (không đổi UX ngoài).
2. Bổ sung `analysis` object vào response chat.
3. Thêm `AI_ORCHESTRATOR_ENABLED` + `AI_PROSODY_ENABLED` vào env + compose.
4. Tạo Admin tab “AI Hybrid” đọc từ log `AI_USAGE`.
5. Viết script smoke test cho `/api/chat` và `/api/cv/match`.

---

## 9) Tiêu chí “Top 5%” để trình bày với nhà tuyển dụng/nhà đầu tư
1. Có model chuyên biệt tự phát triển (không chỉ gọi LLM).
2. Có benchmark định lượng trước/sau.
3. Có routing + fallback + observability production.
4. Có khả năng scale 100-1000 users với chi phí kiểm soát.
5. Có data/eval loop để liên tục cải thiện.

