# SpeakCV Level 5 - Detailed Implementation

## 0) Scope
Mục tiêu: triển khai kiến trúc Hybrid AI cho 2 luồng trọng tâm trước:
1. Interview Coach
2. CV Matcher

Không làm ngay trong phase này:
- GNN training production-scale
- MediaPipe visual cue production
- Fine-tuned SLM full pipeline

Các phần đó sẽ nằm ở Phase 3+ sau khi MVP ổn định.

---

## 1) Target Architecture (MVP -> Production)

## 1.1 Runtime pipeline
1. Client gửi request interview/cv.
2. `orchestrator` quyết định step nào bật dựa trên feature flags.
3. Gọi model chuyên biệt:
   - ASR/quality
   - Prosody scoring
   - Skill graph scoring
   - Inflation classifier
4. Gọi LLM để reasoning/generation dựa trên outputs chuyên biệt.
5. Trả response tổng hợp + explainability + usage metadata.
6. Ghi observability events cho từng step.

## 1.2 Feature flags
- `AI_ORCHESTRATOR_ENABLED=1`
- `AI_PROSODY_ENABLED=1`
- `AI_SKILL_GRAPH_ENABLED=1`
- `AI_INFLATION_CLASSIFIER_ENABLED=1`
- `AI_TRANSCRIPT_CONFIRM_ENABLED=1`

---

## 2) Backend Implementation (file-by-file)

## 2.1 New files

### A) `src/backend/app/services/orchestrator.py`
Chức năng:
- Entry point cho 2 pipeline:
  - `run_interview_pipeline(...)`
  - `run_cv_match_pipeline(...)`
- Đọc feature flags.
- Gọi service theo thứ tự.
- Merge outputs thành response chuẩn.

Interface đề xuất:
```python
class PipelineResult(TypedDict):
    content: str
    analysis: dict
    usage: dict
    trace_id: str
```

### B) `src/backend/app/services/asr_service.py`
Chức năng:
- Chuẩn hóa transcript quality (dù transcript từ frontend hay provider).
- Hàm:
  - `estimate_transcript_confidence(text: str, lang: str) -> float`
  - `needs_confirmation(confidence: float, threshold: float=0.65) -> bool`

V1: heuristic confidence (không đợi model riêng).

### C) `src/backend/app/services/prosody_service.py`
Chức năng:
- V1: rule-based từ metadata (duration, word count, pauses/fillers nếu có).
- V2: model ONNX/PyTorch.

Output chuẩn:
```json
{
  "pace_wpm": 132,
  "pause_ratio": 0.18,
  "filler_rate": 0.04,
  "confidence_score": 0.76,
  "version": "prosody-v1"
}
```

### D) `src/backend/app/services/skill_graph_service.py`
Chức năng:
- Input: extracted skills từ CV + JD.
- V1 score bằng weighted graph rules:
  - direct match
  - prerequisite penalty
  - adjacency bonus

Output:
```json
{
  "graph_score": 0.71,
  "missing_prerequisites": ["Data Structures", "System Design"],
  "matched_paths": [["Python","FastAPI","Microservices"]],
  "version": "skill-graph-v1"
}
```

### E) `src/backend/app/services/inflation_classifier.py`
Chức năng:
- V1: inference bằng feature rules hoặc model baseline.
- V2: LightGBM model file.

Output:
```json
{
  "label": "medium",
  "probability": 0.64,
  "signals": ["too_many_senior_keywords", "years_vs_scope_mismatch"],
  "version": "inflation-v1"
}
```

### F) `src/backend/app/services/ai_observability.py`
Chức năng:
- Emit event thống nhất:
  - `ai.route`
  - `ai.step.success`
  - `ai.step.error`
  - `ai.pipeline.complete`
- Ghi JSON line vào `AI_USAGE_LOG_FILE`.

---

## 2.2 Existing files to modify

### A) `src/backend/app/models.py`
Thêm schema:
- Request interview:
  - `lang: Optional[str]`
  - `audio_meta: Optional[dict]` (duration_ms, energy, pauses)
- Response interview:
  - `analysis: dict`
  - `usage: dict`
  - `trace_id: str`

### B) `src/backend/app/routers/interview.py`
Thay flow gọi trực tiếp LLM thành:
1. Build context/messages.
2. `result = orchestrator.run_interview_pipeline(...)`
3. Return `result.content` + `result.analysis` + `result.usage`.

Thêm logic transcript confirm:
- Nếu `analysis.transcript_confidence < threshold`:
  - trả message confirm thay vì gửi thẳng sang LLM (feature-flag controlled).

### C) `src/backend/app/routers/cv.py`
Flow mới:
1. LLM extract skill entities.
2. skill graph scoring.
3. inflation classification.
4. LLM explain final result.

### D) `src/backend/app/ai_service.py`
Giữ làm provider layer:
- Routing model theo env (đã có).
- Trả structured usage fields nếu có.
- Chuẩn hóa error object để orchestrator xử lý fallback tốt hơn.

### E) `src/backend/app/routers/admin.py`
Thêm endpoint:
- `GET /api/admin/ai-hybrid-metrics`
  - model mix
  - success/error by step
  - p50/p95 latency
  - cost/session estimate

---

## 3) Frontend Implementation (file-by-file)

## 3.1 New files

### A) `src/frontend/components/Interview/SignalCards.tsx`
Hiển thị 4 card:
- Transcript Confidence
- Pace (WPM)
- Pause Ratio
- Confidence Score

### B) `src/frontend/components/Interview/TranscriptConfirmModal.tsx`
Khi confidence thấp:
- Show transcript
- Cho sửa trước khi gửi

### C) `src/frontend/components/Admin/AIHybridTab.tsx`
Charts:
- model mix pie
- step latency bar
- error rate line
- cost/session trend

---

## 3.2 Existing files to modify

### A) `src/frontend/hooks/useChat.ts`
- Gửi `lang`, `audio_meta`.
- Xử lý response `analysis` và set state cho SignalCards.
- Nếu `needs_confirmation` -> mở modal.

### B) `src/frontend/services/api.ts`
- Update typing cho `/api/chat` response.
- Add API call `getAIHybridMetrics()`.

### C) `src/frontend/app/interview/page.tsx`
- Render `SignalCards`.
- Render `TranscriptConfirmModal` conditionally.

### D) `src/frontend/app/admin/page.tsx`
- Add tab “AI Hybrid” -> `AIHybridTab`.

---

## 4) Env & Docker Changes

## 4.1 Root `.env.example`
Add:
- `AI_ORCHESTRATOR_ENABLED=1`
- `AI_PROSODY_ENABLED=1`
- `AI_SKILL_GRAPH_ENABLED=1`
- `AI_INFLATION_CLASSIFIER_ENABLED=1`
- `AI_TRANSCRIPT_CONFIRM_ENABLED=1`
- `ASR_MIN_CONFIDENCE=0.65`
- `PROSODY_MODEL_PATH=/models/prosody-v1.onnx`
- `CLASSIFIER_MODEL_PATH=/models/cv-inflation-v1.pkl`

## 4.2 `src/backend/.env.example`
Đồng bộ biến tương ứng.

## 4.3 `docker-compose.yml`
Backend:
- đảm bảo pass toàn bộ env trên.
- mount model dir:
  - `./src/backend/models:/models`

---

## 5) API Contract Details

## 5.1 Interview response contract
```json
{
  "ai_response": "...",
  "analysis": {
    "lang": "en",
    "transcript_confidence": 0.82,
    "needs_confirmation": false,
    "prosody": {
      "pace_wpm": 128,
      "pause_ratio": 0.16,
      "filler_rate": 0.03,
      "confidence_score": 0.79,
      "version": "prosody-v1"
    },
    "pipeline": {
      "version": "interview-hybrid-v1",
      "models_used": ["whisper", "prosody-v1", "cx/gpt-5.3-codex-none"]
    }
  },
  "usage": {
    "cache_hit": false,
    "provider_calls": 1,
    "input_tokens_est": 650,
    "output_tokens_est": 180,
    "latency_ms": 1480
  },
  "trace_id": "..."
}
```

## 5.2 CV match response contract
```json
{
  "scores": {
    "semantic_score": 0.74,
    "graph_score": 0.69,
    "final_score": 0.71
  },
  "inflation_risk": {
    "label": "medium",
    "probability": 0.64,
    "signals": ["years_vs_scope_mismatch"]
  },
  "skill_gaps": ["System Design"],
  "reasoning": "...",
  "trace_id": "..."
}
```

---

## 6) Evaluation & Data Loop

## 6.1 Dataset
1. Interview set (EN/VI): 200 samples.
2. CV-JD labeled set: 300 pairs.
3. Inflation labels: 500 CV snippets.

## 6.2 Metrics
- Interview: transcript confidence proxy, user correction rate, response quality rating.
- CV match: Precision@5, NDCG@5.
- Classifier: F1, AUC.
- System: P95 latency, error rate, cost/session.

## 6.3 Nightly report
Thêm script:
- `src/backend/scripts/hybrid_eval_report.py`
Output:
- `src/backend/reports/hybrid_eval_YYYYMMDD.json`

---

## 7) Rollout Plan

## Stage A (Internal)
- Enable all features for admin only.
- Verify logs + dashboard + no API breakage.

## Stage B (10% users)
- Bật `AI_PROSODY_ENABLED`, `AI_INFLATION_CLASSIFIER_ENABLED`.
- Theo dõi error rate 48h.

## Stage C (30% -> 100%)
- Nếu KPI đạt ngưỡng, mở rộng traffic.
- Nếu lỗi tăng, rollback bằng feature flag.

---

## 8) Test Checklist (must-pass)

## 8.1 Backend
1. `/api/chat` trả `analysis` khi prosody bật.
2. Low confidence transcript trả `needs_confirmation=true`.
3. `/api/cv/match` trả đủ `semantic/graph/final/inflation`.
4. Nếu model chuyên biệt fail, pipeline vẫn có output fallback.

## 8.2 Frontend
1. SignalCards render đúng khi có analysis.
2. Confirm modal mở đúng khi confidence thấp.
3. CV breakdown hiển thị đầy đủ.
4. Admin AI Hybrid tab load metric thành công.

## 8.3 E2E
1. Mic EN nói 3 câu kỹ thuật, không bị mất pipeline.
2. CV mẫu tốt/xấu cho ra score khác biệt hợp lý.
3. Không có lỗi JS console block flow.

---

## 9) Definition of Done (Level 5 MVP)
1. Có 2 model chuyên biệt chạy thật (prosody + inflation classifier).
2. Có pipeline hybrid hoạt động ở interview và CV matcher.
3. Có dashboard AI hybrid metric.
4. Có evaluation report trước/sau baseline.
5. Có feature-flag rollout + rollback an toàn.

---

## 10) Immediate Execution Order (tuần này)
1. Implement backend orchestrator + prosody v1.
2. Implement `/api/chat` analysis response + transcript confirm.
3. Implement CV graph scorer v1 + inflation v1.
4. Update frontend Interview + CV + Admin tabs.
5. Add env/docs + smoke tests + deploy with flags.
