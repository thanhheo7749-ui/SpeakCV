# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

from datetime import datetime, timedelta, timezone
import io

import pdfplumber
from sqlalchemy.orm import Session


def extract_text_from_file(content: bytes, filename: str) -> str:
    """Extract text from a PDF or plain text file."""
    text = ""
    try:
        if filename.lower().endswith(".pdf"):
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
        else:
            text = content.decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"[WARN] File content extraction error: {e}")
        text = "Cannot read the content of this file."
    return text


def compress_image(content: bytes) -> bytes:
    """Image processing placeholder."""
    return content


def sync_user_tokens(user, db: Session):
    """Check and reset tokens daily based on UTC+7 timezone (Lazy Evaluation)."""
    tz_vn = timezone(timedelta(hours=7))
    now_vn = datetime.now(tz_vn)
    current_date = now_vn.date()

    if not user.last_token_reset_date or user.last_token_reset_date < current_date:
        user.last_token_reset_date = current_date
        user.credits = 10000 if user.plan == "pro" else 100
        db.commit()
        db.refresh(user)
