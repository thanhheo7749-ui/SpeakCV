# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

from datetime import date
from typing import Any, List, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator


# ── Profile & Experience ──────────────────────

class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None
    github: Optional[str] = None
    linkedin: Optional[str] = None
    summary: Optional[str] = None
    skills: Optional[str] = None
    avatar: Optional[str] = None
    master_cv_text: Optional[str] = None
    master_cv_structured: Optional[dict[str, Any]] = None


class ExperienceCreate(BaseModel):
    company_name: str
    position: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_current: bool = False
    description: Optional[str] = None


class EducationCreate(BaseModel):
    school_name: str
    degree: str
    major: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None


# ── Interview & Chat ─────────────────────────

class ChatRequest(BaseModel):
    user_text: str
    jd_text: str = ""
    voice_id: str = "en-US-AndrewMultilingualNeural"
    lang: str = "vi"
    mode: str = "general"
    chat_history: list = Field(default_factory=list)
    interview_context: Optional[dict[str, Any]] = None
    target_topics: List[str] = Field(default_factory=list)
    audio_meta: Optional[dict[str, Any]] = None
    current_topic: Optional[str] = None
    low_latency: bool = True
    trace_id: Optional[str] = None


class HintRequest(BaseModel):
    last_question: str
    jd_text: str = ""
    lang: str = "vi"


class ReportRequest(BaseModel):
    history: str
    jd_text: str = ""
    position: str = "Chưa xác định"
    history_id: Optional[int] = None
    interview_type: str = "free"
    question_limit: int = 0
    time_limit: int = 0


# ── CV Features ──────────────────────────────

class CVGenRequest(BaseModel):
    user_info: str
    position: str
    company: str
    style_instruction: str = ""


class CVRewriteRequest(BaseModel):
    cv_text: str
    template_style: str = "harvard"


class CVTailorRequest(BaseModel):
    master_cv_json: dict
    jd_text: str


class CVParseMasterCVRequest(BaseModel):
    raw_text: Optional[str] = None
    cv_text: Optional[str] = None

    @model_validator(mode="after")
    def ensure_text_present(self) -> "CVParseMasterCVRequest":
        text = (self.raw_text or self.cv_text or "").strip()
        if not text:
            raise ValueError("Either 'raw_text' or 'cv_text' must be provided.")
        self.raw_text = text
        self.cv_text = text
        return self


class InterviewContextRequest(BaseModel):
    cv_text: str
    jd_text: str


class InterviewContextData(BaseModel):
    match_score: float
    highlighted_strengths: List[str] = Field(default_factory=list)
    skill_gaps: List[str] = Field(default_factory=list)
    target_topics: List[str] = Field(default_factory=list)


class InterviewContextResponse(BaseModel):
    interview_context: InterviewContextData


# ── Auth & Users ─────────────────────────────

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    credits: int = 100


class AdminUserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "user"
    credits: int = 100
    plan: str = "free"


class AdminUserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[str] = None
    credits: Optional[int] = None
    plan: Optional[str] = None
    password: Optional[str] = None


class GoogleAuthRequest(BaseModel):
    token: str


class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    user_name: str
    role: str = "user"


# ── Interview Config & Templates ─────────────

class RenameRequest(BaseModel):
    title: str


class UpdateInterviewConfig(BaseModel):
    interview_type: str = "free"
    question_limit: int = 5
    time_limit: int = 120


class JDTemplateRequest(BaseModel):
    title: str
    description: str


# ── Admin & AI Brain ─────────────────────────

class AddCreditRequest(BaseModel):
    amount: int


class SystemConfigUpdate(BaseModel):
    system_prompt: str
    temperature: float
    ai_enable_brain_retrieval: Optional[bool] = None
    ai_brain_ingestion_enrichment_enabled: Optional[bool] = None


class AIBrainCreateVersionRequest(BaseModel):
    version: str
    name: str = "speakcv-interviewer-brain"


class AIBrainIngestionStartRequest(BaseModel):
    file_key: str
    version: Optional[str] = None


class AIBrainCandidateDecision(BaseModel):
    candidate_ids: List[int] = Field(default_factory=list)


class AIBrainApplyDraftRequest(BaseModel):
    accept_all_high_confidence: bool = True
    confidence_threshold: float = 0.65


class AIBrainPublishRequest(BaseModel):
    version: str


class AIBrainAssemblePromptRequest(BaseModel):
    version: Optional[str] = None
    job_role: str = ""
    seniority: str = ""
    interview_mode: str = "general"
    skill_tags: List[str] = Field(default_factory=list)
    max_items: int = 12
    max_chars: int = 3500


class AIBrainNodePayload(BaseModel):
    id: str
    type: str
    label: str
    content: str
    tags: List[str] = Field(default_factory=list)
    weight: float = 0.7
    active: bool = True


class AIBrainEdgePayload(BaseModel):
    id: str
    source: str
    target: str
    type: str
    weight: float = 0.7


class AIBrainImportRequest(BaseModel):
    version: str
    brain_name: str = "speakcv-interviewer-brain"
    nodes: List[AIBrainNodePayload] = Field(default_factory=list)
    edges: List[AIBrainEdgePayload] = Field(default_factory=list)


class AIBrainTextPreviewRequest(BaseModel):
    text: str
    strict: bool = False
    max_candidates: int = 300


class AIBrainTextImportRequest(BaseModel):
    version: str
    text: str
    strict: bool = False
    max_candidates: int = 300


class AIBrainUpdateNodeRequest(BaseModel):
    label: Optional[str] = None
    content: Optional[str] = None
    tags: Optional[List[str]] = None
    weight: Optional[float] = None
    active: Optional[bool] = None


class AIBrainUpdateEdgeRequest(BaseModel):
    source: Optional[str] = None
    target: Optional[str] = None
    type: Optional[str] = None
    weight: Optional[float] = None


class AIBrainValidateRequest(BaseModel):
    version: str


class AIBrainRejectJobRequest(BaseModel):
    reason: str = "manual_reject"


class AIBrainUpdateCandidateDecision(BaseModel):
    accepted_ids: List[int] = Field(default_factory=list)
    rejected_ids: List[int] = Field(default_factory=list)


# ── Support ──────────────────────────────────

class SupportMessageCreate(BaseModel):
    message: str


class SupportMessageResponse(BaseModel):
    id: int
    user_id: int
    admin_id: Optional[int] = None
    message: str
    sender_type: str
    is_read: bool
    created_at: str

    model_config = ConfigDict(from_attributes=True)


class QuotaResponse(BaseModel):
    remaining: int  # -1 = unlimited (pro)
    limit: int      # -1 = unlimited (pro)


class UnreadCountResponse(BaseModel):
    unread_count: int


# ── CV Makeover JSON Schema ──────────────────

class CVPersonalInfo(BaseModel):
    name: Optional[str] = ""
    title: Optional[str] = ""
    email: Optional[str] = ""
    phone: Optional[str] = ""
    linkedin: Optional[str] = ""
    location: Optional[str] = ""
    summary: Optional[str] = ""


class CVExperienceItem(BaseModel):
    company: Optional[str] = ""
    role: Optional[str] = ""
    period: Optional[str] = ""
    achievements: Optional[List[str]] = Field(default_factory=list)


class CVEducationItem(BaseModel):
    school: Optional[str] = ""
    degree: Optional[str] = ""
    period: Optional[str] = ""


class CVProjectItem(BaseModel):
    name: Optional[str] = ""
    description: Optional[str] = ""
    technologies: Optional[List[str]] = Field(default_factory=list)


class CVAnalysisFeedback(BaseModel):
    strengths: Optional[List[str]] = Field(default_factory=list)
    weaknesses: Optional[List[str]] = Field(default_factory=list)
    overall_score: Optional[int] = 0


class CVMakeoverData(BaseModel):
    analysis_feedback: Optional[CVAnalysisFeedback] = Field(default_factory=CVAnalysisFeedback)
    personal_info: Optional[CVPersonalInfo] = Field(default_factory=CVPersonalInfo)
    skills: Optional[List[str]] = Field(default_factory=list)
    experience: Optional[List[CVExperienceItem]] = Field(default_factory=list)
    education: Optional[List[CVEducationItem]] = Field(default_factory=list)
    projects: Optional[List[CVProjectItem]] = Field(default_factory=list)
