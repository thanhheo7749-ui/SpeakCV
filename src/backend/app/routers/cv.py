# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

import io
import json

import docx
import pdfplumber
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import StreamingResponse

from .. import models
from ..ai_service import call_ai_chat, call_ai_chat_stream
from ..core.rate_limit import enforce_rate_limit, enforce_upload_size
from ..services.interview_context import analyze_interview_context
from .cv_prompts import CV_INDUSTRY_TONES, CV_JSON_SYSTEM_PROMPT, CV_TAILOR_SYSTEM_PROMPT

router = APIRouter()


async def extract_text_from_cv(file: UploadFile) -> str:
    """Extract plain text from PDF or Word (DOCX) CV files with size limit guard."""
    content = await file.read()
    enforce_upload_size(content)
    filename = (file.filename or "").lower()

    extracted_text = ""

    if filename.endswith(".pdf"):
        try:
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        extracted_text += text + "\n"
        except Exception as e:
            print(f"PDF read error: {e}")
            raise HTTPException(status_code=400, detail="Cannot read PDF file")

    elif filename.endswith((".doc", ".docx")):
        try:
            doc = docx.Document(io.BytesIO(content))
            for para in doc.paragraphs:
                if para.text:
                    extracted_text += para.text + "\n"
        except Exception as e:
            print(f"Word file read error: {e}")
            raise HTTPException(status_code=400, detail="Cannot read Word file")
    else:
        raise HTTPException(status_code=400, detail="Only PDF or Word (DOCX) files are supported.")

    return extracted_text.strip()


def strip_markdown_wrapper(text: str) -> str:
    """Remove ```json ... ``` wrappers that LLMs sometimes add despite instructions."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines)
    return cleaned


def parse_and_validate_cv(raw_text: str) -> dict:
    """Parse JSON or raw CV text into validated CVMakeoverData dict."""
    cleaned = strip_markdown_wrapper(raw_text)
    if cleaned.startswith("{"):
        cv_json = json.loads(cleaned)
        validated = models.CVMakeoverData(**cv_json)
        return validated.model_dump()

    # Plain extracted CV text -> ask AI to structure it into CVMakeoverData JSON
    messages = [
        {"role": "system", "content": CV_JSON_SYSTEM_PROMPT + CV_INDUSTRY_TONES["tech"]},
        {"role": "user", "content": f"Đây là nội dung CV cần chuẩn hóa sang JSON:\n\n{raw_text[:12000]}"},
    ]
    ai_raw = call_ai_chat(
        messages=messages,
        model="gpt-4.1-mini",
        temperature=0.2,
        response_format={"type": "json_object"},
        timeout=90,
    )
    ai_cleaned = strip_markdown_wrapper(ai_raw)
    cv_json = json.loads(ai_cleaned)
    validated = models.CVMakeoverData(**cv_json)
    return validated.model_dump()


@router.post("/api/cv/parse-master-cv")
async def parse_master_cv_route(request: models.CVParseMasterCVRequest, http_req: Request):
    enforce_rate_limit(http_req, bucket="cv_parse", limit=20, window_seconds=60)
    try:
        cv_data = parse_and_validate_cv(request.raw_text or "")
        return {"cv_data": cv_data}
    except HTTPException:
        raise
    except Exception as parse_err:
        print(f"[WARN] CV parse/validation error: {parse_err}")
        raise HTTPException(status_code=400, detail="Không thể chuẩn hóa nội dung CV. Vui lòng thử lại.")


@router.post("/api/cv/interview-context", response_model=models.InterviewContextResponse)
async def analyze_interview_context_route(request: models.InterviewContextRequest):
    return {
        "interview_context": analyze_interview_context(request.cv_text, request.jd_text),
    }


@router.post("/api/cv/extract-text")
async def extract_cv_text(http_req: Request, file: UploadFile = File(...)):
    enforce_rate_limit(http_req, bucket="cv_extract", limit=30, window_seconds=60)
    extracted_text = await extract_text_from_cv(file)
    return {"extracted_text": extracted_text}


@router.post("/api/generate-cv")
async def generate_cv(request: models.CVGenRequest, http_req: Request):
    enforce_rate_limit(http_req, bucket="cv_gen", limit=15, window_seconds=60)
    try:
        system_prompt = f"Viết CV HTML cho {request.position} tại {request.company}. {request.style_instruction}"
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": request.user_info},
        ]
        result = call_ai_chat(messages=messages, model="gpt-4.1", timeout=120)
        return {"content": result.replace("```html", "").replace("```", "")}
    except Exception as e:
        print(f"[ERROR] CV generation error: {e}")
        return {"content": f"<p>System error: {e}</p>"}


@router.post("/api/review-cv")
async def review_cv(
    http_req: Request,
    file: UploadFile = File(...),
    jd_text: str = Form("Không có JD"),
):
    enforce_rate_limit(http_req, bucket="cv_review", limit=15, window_seconds=60)
    try:
        cv_text = await extract_text_from_cv(file)
        if not cv_text:
            return StreamingResponse(
                iter(["Không thể trích xuất nội dung từ file CV này. Vui lòng thử file khác."]),
                media_type="text/event-stream",
            )

        system_prompt = (
            "You are an expert ATS system. Evaluate the candidate's CV against the JD. "
            "Output a beautifully formatted Markdown report in Vietnamese (DO NOT USE JSON). "
            "Include these sections: 🎯 Match Percentage (e.g., 85%), 🔑 Missing Keywords, and "
            "📝 Detailed Feedback (Positive & Areas for Improvement). Use emojis, bold text, and bullet points."
        )
        prompt = f"Here is the extracted text from a candidate's CV: {cv_text}.\nHere is the JD: {jd_text}.\nPlease evaluate."
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ]
        return StreamingResponse(
            call_ai_chat_stream(messages=messages, model="gpt-4.1", timeout=90),
            media_type="text/event-stream",
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] CV review error: {e}")
        return StreamingResponse(iter([f"CV read error: {str(e)}"]), media_type="text/event-stream")


@router.post("/api/cv/upload-makeover")
async def upload_makeover_cv(
    http_req: Request,
    file: UploadFile = File(...),
    industry: str = Form("tech"),
):
    enforce_rate_limit(http_req, bucket="cv_makeover", limit=15, window_seconds=60)
    try:
        cv_text = await extract_text_from_cv(file)
        if not cv_text:
            raise HTTPException(
                status_code=400,
                detail="Không thể trích xuất nội dung từ file CV. Vui lòng thử file khác.",
            )

        industry_tone = CV_INDUSTRY_TONES.get(industry, CV_INDUSTRY_TONES["tech"])
        system_prompt = CV_JSON_SYSTEM_PROMPT + industry_tone
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Đây là nội dung CV cần phân tích và viết lại:\n\n{cv_text}"},
        ]

        result = call_ai_chat(
            messages=messages,
            model="gpt-4.1",
            temperature=0.5,
            response_format={"type": "json_object"},
            timeout=120,
        )

        try:
            cv_data = parse_and_validate_cv(result)
        except Exception as parse_err:
            print(f"[WARN] JSON parse/validation error: {parse_err}")
            raise HTTPException(status_code=500, detail="AI trả về JSON không hợp lệ. Vui lòng thử lại.")

        return {"cv_data": cv_data, "extracted_text": cv_text}

    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] CV makeover error: {e}")
        raise HTTPException(status_code=500, detail=f"Chỉnh sửa CV thất bại: {str(e)}")


@router.post("/api/cv/tailor")
async def tailor_cv(request: models.CVTailorRequest, http_req: Request):
    enforce_rate_limit(http_req, bucket="cv_tailor", limit=15, window_seconds=60)
    try:
        jd_text = request.jd_text.strip()
        if not jd_text:
            raise HTTPException(status_code=400, detail="Không có nội dung Job Description (JD).")

        if len(jd_text) > 5000:
            jd_text = jd_text[:5000] + "..."

        user_prompt = (
            f"Đây là Job Description (JD):\n\n{jd_text}\n\n---\n\n"
            f"Đây là CV gốc (JSON) cần được cấu trúc lại và tối ưu:\n\n"
            f"{json.dumps(request.master_cv_json, ensure_ascii=False)}"
        )
        messages = [
            {"role": "system", "content": CV_TAILOR_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        result = call_ai_chat(
            messages=messages,
            model="gpt-4.1",
            temperature=0.3,
            response_format={"type": "json_object"},
            timeout=120,
        )

        try:
            cleaned = strip_markdown_wrapper(result)
            raw_json = json.loads(cleaned)
            tailor_summary = raw_json.get("analysis_feedback") or raw_json.get("tailor_summary") or {}
            validated = models.CVMakeoverData(**raw_json)
            cv_data = validated.model_dump()
        except Exception as parse_err:
            print(f"[WARN] JSON parse/validation error during tailoring: {parse_err}")
            raise HTTPException(status_code=500, detail="AI trả về JSON không hợp lệ. Vui lòng thử lại.")

        return {"cv_data": cv_data, "tailor_summary": tailor_summary}
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] CV tailor error: {e}")
        raise HTTPException(status_code=500, detail=f"Tối ưu hóa CV thất bại: {str(e)}")
