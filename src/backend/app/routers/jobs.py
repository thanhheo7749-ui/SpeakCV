# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

import json
from fastapi import APIRouter, File, HTTPException, Request, UploadFile

from ..ai_service import call_ai_chat
from ..core.rate_limit import enforce_rate_limit
from .cv import extract_text_from_cv, strip_markdown_wrapper

router = APIRouter()

MOCK_JOBS = [
    {
        "id": 1,
        "company": "Công ty VNG",
        "role": "Tester",
        "requirements": "2 năm kinh nghiệm Manual Test, viết test case, kiểm thử chức năng/hồi quy/thăm dò trên Web/Mobile. Biết dùng Jira, DevTools. Ưu tiên biết Automation (Selenium, Cypress).",
    },
    {
        "id": 2,
        "company": "Công ty Luật TNHH Everest",
        "role": "Luật sư",
        "requirements": "Có Thẻ luật sư hoặc Chứng chỉ hành nghề. Có kinh nghiệm giải quyết vụ việc dân sự, hình sự. Tư vấn, soạn thảo văn bản pháp lý, tham gia tố tụng.",
    },
    {
        "id": 3,
        "company": "Công ty Cổ Phần Quốc tế HOMEFARM",
        "role": "Kế Toán Tổng Hợp",
        "requirements": "Tốt nghiệp ĐH Kế toán/Tài chính, 3 năm kinh nghiệm. Quyết toán thuế, báo cáo tài chính, quản trị doanh thu chi phí, kế toán xuất nhập khẩu (L/C, T/T). Biết tiếng Anh/Trung là lợi thế.",
    },
    {
        "id": 4,
        "company": "CÔNG TY CỔ PHẦN SỮA VIỆT NAM (Vinamilk)",
        "role": "Trưởng nhóm Marketing",
        "requirements": "3-5 năm kinh nghiệm Marketing, từng làm FMCG. Xây dựng chiến lược, chạy chiến dịch đa kênh (Facebook, TikTok), quản lý ngân sách ROI, định vị thương hiệu.",
    },
    {
        "id": 5,
        "company": "Công ty gia công cơ khí chính xác Sukavina",
        "role": "Kỹ sư cơ khí",
        "requirements": "Đại học chuyên ngành Cơ khí/Chế tạo máy. 3 năm kinh nghiệm thiết kế khuôn, đồ gá. Thành thạo phần mềm 3D/2D (Inventor, Solidworks, AutoCAD). Đọc hiểu bản vẽ, sức bền vật liệu.",
    },
]


@router.post("/api/jobs/match")
async def match_jobs(http_req: Request, file: UploadFile = File(...)):
    enforce_rate_limit(http_req, bucket="jobs_match", limit=15, window_seconds=60)
    try:
        cv_text = await extract_text_from_cv(file)
        if not cv_text:
            raise HTTPException(status_code=400, detail="Cannot extract text from CV.")

        prompt = (
            f"Dưới đây là CV ứng viên: {cv_text}. Và danh sách 5 công việc: {MOCK_JOBS}. "
            "Hãy chọn ra 2 công việc PHÙ HỢP NHẤT với CV này. Trả về kết quả STRICTLY dưới dạng JSON array "
            "chứa các object: 'company', 'role', 'match_percentage' (số nguyên), 'reason' (1 câu giải thích tại sao hợp)."
        )
        content = call_ai_chat(
            messages=[{"role": "user", "content": prompt}],
            model="gpt-4.1",
            temperature=0.2,
            timeout=90,
        )
        cleaned = strip_markdown_wrapper(content)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as de:
            print(f"JSON Decode Error: {de}. Raw content: {cleaned[:200]}")
            return []
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] Job match error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
