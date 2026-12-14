# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from ..auth.security import get_password_hash
from ..core.config import settings
from . import sql_models


DEFAULT_JD_TEMPLATES = [
    {
        "title": "Frontend Developer (React / Next.js)",
        "description": (
            "We are hiring a Frontend Engineer experienced in React, Next.js App Router, TypeScript, "
            "and Tailwind CSS. Responsibilities include building responsive interfaces, optimizing Core "
            "Web Vitals, managing state cleanly, integrating REST/WebSocket APIs, and collaborating with "
            "design and backend engineers."
        ),
    },
    {
        "title": "Backend Engineer (Python / FastAPI)",
        "description": (
            "Looking for a Backend Developer skilled in Python, FastAPI, SQLAlchemy, PostgreSQL/MySQL, "
            "Redis caching, authentication (JWT/OAuth2), and Docker. You will design scalable REST APIs, "
            "write automated pytest suites, optimize SQL queries, and maintain reliable production services."
        ),
    },
    {
        "title": "Fullstack Software Engineer",
        "description": (
            "Seeking a Fullstack Engineer comfortable across TypeScript/React on the frontend and "
            "Python or Node.js APIs on the backend. Strong understanding of relational database modeling, "
            "CI/CD pipelines, system design trade-offs, and pragmatic product delivery."
        ),
    },
    {
        "title": "AI / LLM Application Engineer",
        "description": (
            "Join our AI product team building evaluation pipelines, prompt orchestration, RAG retrieval, "
            "latency optimization, and guardrails for conversational voice and document-intelligence features."
        ),
    },
]

DEFAULT_COMPANY_QUESTIONS = [
    {
        "company_name": "VNG",
        "position": "Frontend Developer",
        "question_text": "Giải thích cách React reconciliation hoạt động và khi nào cần tối ưu bằng memo / useMemo?",
        "difficulty": "medium",
    },
    {
        "company_name": "VNG",
        "position": "Backend Engineer",
        "question_text": "Làm thế nào để thiết kế rate limiter phân tán cho API chịu tải cao mà không gây bottleneck?",
        "difficulty": "hard",
    },
    {
        "company_name": "FPT Software",
        "position": "Fullstack Developer",
        "question_text": "So sánh REST API và WebSocket. Trong hệ thống live chat hoặc phỏng vấn realtime bạn chọn cách nào và xử lý reconnect ra sao?",
        "difficulty": "medium",
    },
    {
        "company_name": "Shopee",
        "position": "Backend Engineer",
        "question_text": "How do you prevent overselling during a flash sale with 10,000 concurrent checkout requests?",
        "difficulty": "hard",
    },
    {
        "company_name": "Momo",
        "position": "Software Engineer",
        "question_text": "Kể về một sự cố production nghiêm trọng nhất bạn từng xử lý theo mô hình STAR.",
        "difficulty": "easy",
    },
    {
        "company_name": "Grab",
        "position": "Frontend Engineer",
        "question_text": "How would you diagnose and improve Largest Contentful Paint (LCP) and hydration latency in a Next.js app?",
        "difficulty": "medium",
    },
]

DEMO_MASTER_CV_TEXT = (
    "Minh Nguyen — Fullstack Software Engineer\n"
    "Email: demo@speakcv.app | Location: Ho Chi Minh City, Vietnam\n"
    "Summary: Fullstack engineer with 3+ years building TypeScript/Next.js and Python/FastAPI SaaS platforms.\n"
    "Skills: TypeScript, React, Next.js, Tailwind CSS, Python, FastAPI, PostgreSQL, Docker, CI/CD\n"
    "Experience:\n"
    "- Fullstack Engineer at CloudNova (2024 - Present): Built AI analytics dashboard serving 15k monthly users; cut API P95 latency by 42%.\n"
    "- Frontend Developer at VietTech Studio (2022 - 2024): Migrated legacy SPA to Next.js App Router; improved Lighthouse score from 64 to 95.\n"
)

DEMO_MASTER_CV_STRUCTURED = {
    "analysis_feedback": {
        "strengths": [
            "Clear measurable impact metrics (42% P95 latency drop, Lighthouse 64 -> 95)",
            "Balanced fullstack stack matching modern SaaS job descriptions",
        ],
        "weaknesses": [
            "Could highlight automated testing coverage and observability tooling",
        ],
        "overall_score": 86,
    },
    "personal_info": {
        "name": "Minh Nguyen",
        "title": "Fullstack Software Engineer",
        "email": "demo@speakcv.app",
        "phone": "+84 912 345 678",
        "linkedin": "linkedin.com/in/minh-nguyen-demo",
        "location": "Ho Chi Minh City, Vietnam",
        "summary": "Fullstack engineer with 3+ years building TypeScript/Next.js and Python/FastAPI SaaS products.",
    },
    "skills": [
        "TypeScript",
        "React",
        "Next.js",
        "Tailwind CSS",
        "Python",
        "FastAPI",
        "PostgreSQL",
        "Docker",
        "GitHub Actions",
    ],
    "experience": [
        {
            "company": "CloudNova",
            "role": "Fullstack Software Engineer",
            "period": "2024 - Present",
            "achievements": [
                "Architected real-time AI interview & analytics workflows serving 15,000+ monthly active users",
                "Reduced API P95 latency by 42% through SQL indexing and structured response caching",
            ],
        },
        {
            "company": "VietTech Studio",
            "role": "Frontend Developer",
            "period": "2022 - 2024",
            "achievements": [
                "Led migration to Next.js App Router and Tailwind design tokens, improving Lighthouse score from 64 to 95",
                "Delivered accessible multi-language UI components with zero critical WCAG regressions",
            ],
        },
    ],
    "education": [
        {
            "school": "HUTECH University",
            "degree": "B.S. in Information Technology",
            "period": "2019 - 2023",
        }
    ],
    "projects": [
        {
            "name": "SpeakCV Interview Copilot",
            "description": "Voice-enabled AI interview coach and ATS CV optimizer built with FastAPI and Next.js.",
            "technologies": ["Next.js", "FastAPI", "PostgreSQL", "Gemini API"],
        }
    ],
}


def seed_admin(db: Session) -> None:
    """Create admin account once if missing; only reset password when explicitly enabled."""
    existing = db.query(sql_models.User).filter(sql_models.User.email == settings.ADMIN_EMAIL).first()
    if not existing:
        admin_user = sql_models.User(
            email=settings.ADMIN_EMAIL,
            full_name=settings.ADMIN_NAME,
            hashed_password=get_password_hash(settings.ADMIN_PASSWORD),
            role="admin",
            plan="pro",
            credits=10000,
        )
        db.add(admin_user)
        db.commit()
        print(f"[SEED] Admin account created: {settings.ADMIN_EMAIL}")
        return

    changed = False
    if existing.role != "admin":
        existing.role = "admin"
        changed = True
    if settings.RESET_ADMIN_ON_STARTUP:
        existing.hashed_password = get_password_hash(settings.ADMIN_PASSWORD)
        existing.full_name = settings.ADMIN_NAME
        changed = True
    if changed:
        db.commit()
        print(f"[SEED] Admin account updated: {settings.ADMIN_EMAIL}")


def seed_demo_data(db: Session) -> None:
    """Populate realistic JD templates, approved company questions, and optional Demo account."""
    if db.query(sql_models.JDTemplate).count() == 0:
        for tpl in DEFAULT_JD_TEMPLATES:
            db.add(sql_models.JDTemplate(**tpl))
        db.commit()
        print(f"[SEED] Added {len(DEFAULT_JD_TEMPLATES)} default JD templates.")

    if db.query(sql_models.CompanyQuestion).count() == 0:
        for q in DEFAULT_COMPANY_QUESTIONS:
            db.add(sql_models.CompanyQuestion(**q, is_approved=True))
        db.commit()
        print(f"[SEED] Added {len(DEFAULT_COMPANY_QUESTIONS)} curated company questions.")

    if not settings.ENABLE_DEMO_MODE:
        return

    demo_user = db.query(sql_models.User).filter(sql_models.User.email == settings.DEMO_USER_EMAIL).first()
    if not demo_user:
        demo_user = sql_models.User(
            email=settings.DEMO_USER_EMAIL,
            full_name="Minh Nguyen (Demo)",
            hashed_password=get_password_hash(settings.DEMO_USER_PASSWORD),
            role="user",
            plan="pro",
            credits=10000,
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
        print(f"[SEED] Demo candidate created: {settings.DEMO_USER_EMAIL}")

    profile = db.query(sql_models.UserProfile).filter(sql_models.UserProfile.user_id == demo_user.id).first()
    if not profile:
        profile = sql_models.UserProfile(
            user_id=demo_user.id,
            phone="+84 912 345 678",
            address="Ho Chi Minh City, Vietnam",
            github="https://github.com/speakcv-demo",
            linkedin="https://linkedin.com/in/minh-nguyen-demo",
            summary="Fullstack engineer passionate about AI products, clean architecture, and scalable UX.",
            skills="TypeScript, React, Next.js, Python, FastAPI, PostgreSQL, Docker",
            master_cv_text=DEMO_MASTER_CV_TEXT,
            master_cv_structured=DEMO_MASTER_CV_STRUCTURED,
        )
        db.add(profile)
        db.commit()

    if db.query(sql_models.Experience).filter(sql_models.Experience.user_id == demo_user.id).count() == 0:
        db.add_all(
            [
                sql_models.Experience(
                    user_id=demo_user.id,
                    company_name="CloudNova",
                    position="Fullstack Software Engineer",
                    is_current=True,
                    description="Built real-time AI interview workflows and reduced API P95 latency by 42%.",
                ),
                sql_models.Experience(
                    user_id=demo_user.id,
                    company_name="VietTech Studio",
                    position="Frontend Developer",
                    is_current=False,
                    description="Migrated frontend to Next.js App Router and boosted Lighthouse score from 64 to 95.",
                ),
            ]
        )
        db.commit()

    if db.query(sql_models.InterviewHistory).filter(sql_models.InterviewHistory.user_id == demo_user.id).count() == 0:
        now = datetime.now(timezone.utc)
        sample_histories = [
            sql_models.InterviewHistory(
                user_id=demo_user.id,
                title="Frontend Developer — React & Performance",
                position="Frontend Developer",
                score=7.4,
                overall_feedback="Nắm vững React hooks và Next.js App Router; cần nêu rõ số liệu đo đạc hiệu năng hơn.",
                interview_type="timed",
                question_limit=5,
                time_limit=120,
                created_at=now - timedelta(days=5),
                details=[
                    {
                        "question": "Bạn tối ưu render và LCP trong ứng dụng Next.js như thế nào?",
                        "candidate_answer": "Mình dùng Server Components, dynamic import cho chart nặng và tối ưu hình ảnh.",
                        "evaluation": "Đúng trọng tâm, nên bổ sung chỉ số trước/sau khi tối ưu.",
                        "ideal_answer": "Kết hợp Server Components, code-splitting với next/dynamic, font swap và đo bằng Lighthouse/Web Vitals.",
                    }
                ],
            ),
            sql_models.InterviewHistory(
                user_id=demo_user.id,
                title="Backend Engineer — FastAPI & SQL",
                position="Backend Engineer",
                score=8.2,
                overall_feedback="Tư duy thiết kế API và bảo mật tốt, trả lời mạch lạc theo mô hình STAR.",
                interview_type="free",
                question_limit=0,
                time_limit=0,
                created_at=now - timedelta(days=2),
                details=[
                    {
                        "question": "Làm sao tránh N+1 query và đảm bảo an toàn khi xử lý thanh toán?",
                        "candidate_answer": "Dùng joinedload/selectinload, thêm index và kiểm tra trạng thái idempotent trong transaction.",
                        "evaluation": "Trả lời chắc chắn, thể hiện kinh nghiệm production thực tế.",
                        "ideal_answer": "Kết hợp eager loading, index hợp lý, database transaction và idempotency key để chống xử lý trùng.",
                    }
                ],
            ),
            sql_models.InterviewHistory(
                user_id=demo_user.id,
                title="Fullstack Engineer — System Design",
                position="Fullstack Engineer",
                score=8.9,
                overall_feedback="Xuất sắc ở phân tích trade-off, giao tiếp tự tin và có chiều sâu kỹ thuật.",
                interview_type="timed",
                question_limit=5,
                time_limit=120,
                created_at=now - timedelta(hours=6),
                details=[
                    {
                        "question": "Thiết kế hệ thống phỏng vấn AI realtime chịu lỗi khi nhà cung cấp LLM gặp sự cố?",
                        "candidate_answer": "Tách AI Gateway hỗ trợ fallback đa provider (Gemini -> OpenAI -> Demo), rate-limit theo user và lưu trace_id.",
                        "evaluation": "Kiến trúc rõ ràng, cân nhắc tốt cả chi phí lẫn độ ổn định.",
                        "ideal_answer": "Dùng AI router với timeout + fallback đa nhà cung cấp, circuit breaker, structured logging và graceful degradation.",
                    }
                ],
            ),
        ]
        db.add_all(sample_histories)
        db.commit()


def run_startup_seeding(db: Session) -> None:
    seed_admin(db)
    seed_demo_data(db)
