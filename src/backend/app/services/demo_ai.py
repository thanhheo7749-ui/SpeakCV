# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

"""
Context-aware Bilingual Demo AI Fallback Provider.
Used only when AI_DEMO_FALLBACK=1 and live API keys (Gemini / OpenAI) are
unconfigured or temporarily unavailable/rate-limited.
"""

import json
import re
from typing import Dict, Iterator, List, Optional


_SKILL_CATALOG = [
    "Python", "FastAPI", "Django", "JavaScript", "TypeScript", "React", "Next.js",
    "Vue", "Node.js", "Tailwind CSS", "SQL", "MySQL", "PostgreSQL", "MongoDB",
    "Redis", "Docker", "Kubernetes", "AWS", "Git", "CI/CD", "GraphQL", "REST API",
    "Java", "Spring Boot", "C#", ".NET", "Go", "Testing", "Jira", "Figma",
]


def _extract_system_and_user(messages: List[dict]) -> tuple[str, str]:
    sys_parts = []
    user_parts = []
    for m in messages:
        role = m.get("role", "user")
        content = str(m.get("content", ""))
        if role == "system":
            sys_parts.append(content)
        elif role == "user":
            user_parts.append(content)
    return "\n".join(sys_parts), (user_parts[-1] if user_parts else "")


def _is_english_prompt(system_text: str, user_text: str) -> bool:
    combined = f"{system_text}\n{user_text}".lower()
    if "respond in natural english" in combined or "respond in english only" in combined or "speak in english" in combined:
        return True
    if "trả lời bằng tiếng việt" in combined:
        return False
    if any(ch in combined for ch in "ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ"):
        return False
    return True


def _extract_skills(text: str) -> List[str]:
    lower = text.lower()
    found = [s for s in _SKILL_CATALOG if s.lower() in lower]
    return found[:12] if found else ["Communication", "Problem Solving", "Teamwork", "Git"]


def _build_demo_cv_json(user_text: str) -> str:
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", user_text)
    phone_match = re.search(r"(\+?\d[\d\s\-().]{7,16}\d)", user_text)
    lines = [ln.strip() for ln in user_text.splitlines() if ln.strip() and not ln.strip().startswith("Đây là")]
    name = lines[0][:60] if lines else "SpeakCV Candidate"
    if len(name.split()) > 6:
        name = "SpeakCV Candidate"
    skills = _extract_skills(user_text)

    payload = {
        "analysis_feedback": {
            "strengths": [
                "Cấu trúc kinh nghiệm rõ ràng và có từ khóa kỹ thuật phù hợp vị trí ứng tuyển.",
                "Thể hiện tốt kỹ năng cốt lõi: " + ", ".join(skills[:4]),
            ],
            "weaknesses": [
                "Nên bổ sung thêm số liệu định lượng (%, người dùng, tốc độ tối ưu) cho từng dự án.",
                "Nên nhấn mạnh tác động kinh doanh và vai trò cụ thể của bạn trong nhóm.",
            ],
            "overall_score": 82,
        },
        "personal_info": {
            "name": name,
            "title": "Software Engineer",
            "email": email_match.group(0) if email_match else "candidate@speakcv.app",
            "phone": phone_match.group(0) if phone_match else "+84 900 000 000",
            "linkedin": "linkedin.com/in/candidate",
            "location": "Ho Chi Minh City, Vietnam",
            "summary": "Results-oriented engineer focused on building reliable, scalable web applications and measurable user value.",
        },
        "skills": skills,
        "experience": [
            {
                "company": "Tech Solutions Co.",
                "role": "Software Engineer",
                "period": "2023 - Present",
                "achievements": [
                    "Designed and shipped core product workflows with clean REST APIs and responsive UI.",
                    "Improved system reliability and reduced page load latency by 35% through profiling and caching.",
                ],
            }
        ],
        "education": [
            {
                "school": "University of Technology",
                "degree": "Bachelor of Information Technology",
                "period": "2019 - 2023",
            }
        ],
        "projects": [
            {
                "name": "Portfolio Platform",
                "description": "End-to-end web platform demonstrating clean architecture, automated testing, and cloud deployment.",
                "technologies": skills[:4],
            }
        ],
    }
    return json.dumps(payload, ensure_ascii=False)


def _build_demo_report_json(user_text: str, is_en: bool) -> str:
    qa_pairs = []
    current_q = None
    for raw_line in user_text.splitlines():
        line = raw_line.strip()
        if line.startswith("AI:"):
            if current_q:
                qa_pairs.append((current_q, "Ứng viên chưa trả lời" if not is_en else "Candidate did not answer"))
            current_q = line[3:].strip()
        elif line.startswith("Candidate:") or line.startswith("User:"):
            ans = line.split(":", 1)[1].strip()
            if current_q:
                qa_pairs.append((current_q, ans))
                current_q = None
            else:
                qa_pairs.append(
                    ("Introduce yourself and your recent project." if is_en else "Giới thiệu bản thân và dự án gần đây của bạn.", ans)
                )
    if current_q:
        qa_pairs.append((current_q, "Ứng viên chưa trả lời" if not is_en else "Candidate did not answer"))

    if not qa_pairs:
        qa_pairs.append(
            (
                "Tell me about your background and technical strengths." if is_en else "Hãy giới thiệu bản thân và thế mạnh chuyên môn của bạn.",
                "Candidate provided an introductory overview." if is_en else "Ứng viên đã chia sẻ tổng quan về kinh nghiệm.",
            )
        )

    details = []
    for q, a in qa_pairs[:8]:
        if is_en:
            details.append(
                {
                    "question": q,
                    "candidate_answer": a,
                    "evaluation": "Clear structure and relevant technical vocabulary. Adding concrete metrics (latency, users, impact) would strengthen the answer.",
                    "ideal_answer": "Use the STAR framework: outline the technical context, your specific architectural choice, trade-offs evaluated, and measurable outcome.",
                }
            )
        else:
            details.append(
                {
                    "question": q,
                    "candidate_answer": a,
                    "evaluation": "Trình bày rõ ràng, bám sát trọng tâm câu hỏi. Nên bổ sung thêm số liệu cụ thể (hiệu năng, quy mô, kết quả đo lường) để tăng tính thuyết phục.",
                    "ideal_answer": "Trả lời theo cấu trúc STAR: nêu rõ bối cảnh bài toán, vai trò trực tiếp của bạn, lý do chọn giải pháp kỹ thuật và kết quả định lượng đạt được.",
                }
            )

    payload = {
        "score": 8.0,
        "inferred_position": "Software Engineer",
        "overall_feedback": (
            "Strong foundation and clear communication (Demo AI evaluation). Focus on quantifying business impact and explaining architectural trade-offs."
            if is_en
            else "Nền tảng chuyên môn tốt và giao tiếp mạch lạc (Đánh giá từ Demo AI). Bạn nên bổ sung số liệu định lượng và phân tích rõ trade-off kỹ thuật ở mỗi dự án."
        ),
        "details": details,
    }
    return json.dumps(payload, ensure_ascii=False)


def _build_demo_job_match(user_text: str) -> str:
    lower = user_text.lower()
    if any(k in lower for k in ["test", "qa", "react", "python", "developer", "engineer", "api", "frontend", "backend"]):
        jobs = [
            {
                "company": "Công ty VNG",
                "role": "Tester",
                "match_percentage": 84,
                "reason": "Kinh nghiệm phát triển web/API và sử dụng DevTools giúp bạn nhanh chóng kiểm thử hệ thống thực tế.",
            },
            {
                "company": "CÔNG TY CỔ PHẦN SỮA VIỆT NAM (Vinamilk)",
                "role": "Trưởng nhóm Marketing",
                "match_percentage": 52,
                "reason": "Kỹ năng phân tích dữ liệu và phối hợp sản phẩm có thể hỗ trợ chiến dịch số, dù chuyên môn chính thuộc mảng kỹ thuật.",
            },
        ]
    else:
        jobs = [
            {
                "company": "CÔNG TY CỔ PHẦN SỮA VIỆT NAM (Vinamilk)",
                "role": "Trưởng nhóm Marketing",
                "match_percentage": 78,
                "reason": "Hồ sơ thể hiện kỹ năng giao tiếp, quản lý công việc và định hướng mục tiêu rõ ràng.",
            },
            {
                "company": "Công ty Cổ Phần Quốc tế HOMEFARM",
                "role": "Kế Toán Tổng Hợp",
                "match_percentage": 64,
                "reason": "Kinh nghiệm tổng hợp báo cáo và làm việc quy trình bài bản phù hợp môi trường doanh nghiệp.",
            },
        ]
    return json.dumps(jobs, ensure_ascii=False)


def _build_demo_review_markdown(user_text: str) -> str:
    skills = _extract_skills(user_text)
    return (
        "## 🎯 Tỷ lệ phù hợp ATS: **81%**\n\n"
        "> *Chế độ Demo AI đang hoạt động (chưa cấu hình Gemini/OpenAI API key trực tiếp).*\n\n"
        "### 🔑 Từ khóa nổi bật đã tìm thấy\n"
        f"- {', '.join(f'**{s}**' for s in skills[:6])}\n\n"
        "### ⚠️ Từ khóa & điểm cần bổ sung\n"
        "- Bổ sung chỉ số định lượng cụ thể (ví dụ: giảm thời gian tải trang 35%, phục vụ 10.000+ người dùng).\n"
        "- Thêm từ khóa liên quan tới kiểm thử tự động (**CI/CD**, **Automated Testing**, **Observability**).\n\n"
        "### 📝 Đánh giá chi tiết\n"
        "**Điểm mạnh:**\n"
        "- Bố cục CV rõ ràng, dễ quét qua hệ thống ATS.\n"
        "- Kỹ năng chuyên môn phù hợp với xu hướng tuyển dụng hiện tại.\n\n"
        "**Điểm cần cải thiện:**\n"
        "- Viết lại các đầu dòng kinh nghiệm theo công thức: *Động từ hành động + Công nghệ + Kết quả đo lường*.\n"
        "- Tóm tắt mục tiêu nghề nghiệp ngắn gọn trong 2–3 câu sát với Job Description.\n"
    )


def _build_demo_interview_reply(messages: List[dict], system_text: str, user_text: str) -> str:
    is_en = _is_english_prompt(system_text, user_text)
    turn_index = sum(1 for m in messages if m.get("role") == "user")
    snippet = user_text.strip()[:90]

    if is_en:
        followups = [
            f"Thanks for sharing that! Looking at what you mentioned (\"{snippet}\"), could you walk me through a concrete technical challenge you solved and how you measured the impact?",
            "Good explanation. If traffic doubled overnight on that system, where would the first bottleneck appear and how would you mitigate it?",
            "That makes sense. How do you balance shipping quickly with keeping test coverage, security, and maintainability high?",
            "Great perspective. Tell me about a disagreement you had on an architecture or product decision — how did you align the team?",
        ]
    else:
        followups = [
            f"Cảm ơn chia sẻ của bạn! Từ ý bạn vừa nêu (\"{snippet}\"), bạn có thể kể cụ thể hơn một bài toán kỹ thuật khó nhất bạn từng xử lý và cách bạn đo lường kết quả không?",
            "Cách tiếp cận rất hợp lý. Nếu lưu lượng truy cập hệ thống đó tăng gấp 5 lần đột ngột, theo bạn điểm nghẽn đầu tiên nằm ở đâu và bạn sẽ tối ưu thế nào?",
            "Rất rõ ràng. Trong thực tế làm việc, bạn cân bằng giữa tốc độ ra tính năng và chất lượng kiểm thử, bảo mật ra sao?",
            "Tuyệt vời. Hãy chia sẻ một lần bạn xử lý sự cố production hoặc bất đồng kỹ thuật trong nhóm theo mô hình STAR nhé.",
        ]
    return followups[(max(turn_index, 1) - 1) % len(followups)]


def generate_demo_response(
    messages: List[dict],
    response_format: Optional[Dict] = None,
) -> str:
    system_text, user_text = _extract_system_and_user(messages)
    combined = f"{system_text}\n{user_text}"
    is_json = bool(response_format and response_format.get("type") == "json_object")
    is_en = _is_english_prompt(system_text, user_text)

    if is_json:
        if "inferred_position" in system_text or "overall_feedback" in system_text:
            return _build_demo_report_json(user_text, is_en)
        return _build_demo_cv_json(user_text)

    if "match_percentage" in combined and "company" in combined:
        return _build_demo_job_match(user_text)

    if "expert ats system" in combined.lower() or "missing keywords" in combined.lower():
        return _build_demo_review_markdown(user_text)

    if "viết cv html" in system_text.lower():
        skills = "".join(f"<li>{s}</li>" for s in _extract_skills(user_text)[:6])
        return (
            "<div style='font-family:sans-serif;padding:24px;line-height:1.6'>"
            "<h1>SpeakCV Candidate</h1><p><strong>Software Engineer</strong></p>"
            "<h2>Core Skills</h2><ul>" + skills + "</ul>"
            "<h2>Summary</h2><p>Passionate engineer delivering reliable, user-centric web products.</p></div>"
        )

    if "gợi ý 3 ý ngắn" in system_text.lower() or "3 short bullet-point hints" in system_text.lower():
        if is_en:
            return (
                "• **Context (Situation/Task):** State the project scale and the exact bottleneck you faced.\n"
                "• **Action:** Highlight your technical decision, tools used, and why you chose them over alternatives.\n"
                "• **Result:** Close with a concrete metric (e.g., latency reduced by 40%, zero downtime)."
            )
        return (
            "• **Bối cảnh (STAR):** Nêu ngắn gọn bài toán thực tế và quy mô dự án bạn tham gia.\n"
            "• **Giải pháp (Action):** Tập trung vào quyết định kỹ thuật của riêng bạn và lý do chọn phương án đó.\n"
            "• **Kết quả (Result):** Chốt bằng số liệu cụ thể (tốc độ cải thiện bao nhiêu %, giảm lỗi thế nào)."
        )

    return _build_demo_interview_reply(messages, system_text, user_text)


def generate_demo_stream(messages: List[dict]) -> Iterator[str]:
    text = generate_demo_response(messages=messages, response_format=None)
    chunk_size = 40
    for idx in range(0, len(text), chunk_size):
        yield text[idx : idx + chunk_size]
