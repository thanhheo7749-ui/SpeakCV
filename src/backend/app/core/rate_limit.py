# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

from collections import defaultdict, deque
import threading
import time
from typing import Deque, Dict
from fastapi import HTTPException, Request

from .config import settings


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding-window rate limiter for AI & upload endpoints."""

    def __init__(self) -> None:
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str, limit: int, window_seconds: int) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= limit:
                raise HTTPException(
                    status_code=429,
                    detail="Too many requests. Please wait a moment before trying again.",
                )
            bucket.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


rate_limiter = SlidingWindowRateLimiter()


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        first = forwarded.split(",")[0].strip()
        if first:
            return first
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def enforce_rate_limit(
    request: Request,
    bucket: str,
    limit: int = 30,
    window_seconds: int = 60,
    identity: str | None = None,
) -> None:
    subject = identity or f"ip:{get_client_ip(request)}"
    rate_limiter.check(f"{bucket}:{subject}", limit=limit, window_seconds=window_seconds)


def enforce_upload_size(content: bytes, max_bytes: int | None = None) -> None:
    limit = max_bytes or settings.MAX_UPLOAD_SIZE_BYTES
    if len(content) > limit:
        max_mb = max(1, limit // (1024 * 1024))
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum allowed size of {max_mb} MB.",
        )
