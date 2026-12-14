# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

"""
AI Service Module — Centralized AI API calls.
Primary: Google Gemini REST API v1beta (works cleanly across Python 3.10–3.14)
Secondary: OpenAI-compatible Chat Completions API
Tertiary: Bilingual Demo AI Fallback (when AI_DEMO_FALLBACK=1)
"""

import json
import os
import time
from typing import Iterator

import requests

from .core.config import settings
from .services.demo_ai import generate_demo_response, generate_demo_stream

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

GEMINI_MODEL_MAP = {
    "gpt-4.1-mini": settings.GEMINI_MODEL,
    "gpt-4.1": settings.GEMINI_MODEL,
    "gpt-4o-mini": settings.GEMINI_MODEL,
    "gpt-4o": settings.GEMINI_MODEL,
    "gpt-4": settings.GEMINI_MODEL,
}


def _get_gemini_key() -> str:
    return os.getenv("GEMINI_API_KEY", settings.GEMINI_API_KEY).strip()


def _get_openai_key() -> str:
    return os.getenv("OPENAI_API_KEY", settings.OPENAI_API_KEY).strip()


def _demo_fallback_enabled() -> bool:
    raw = os.getenv("AI_DEMO_FALLBACK")
    if raw is None or raw == "":
        return settings.AI_DEMO_FALLBACK
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _convert_messages_for_gemini(messages: list) -> tuple[str, list]:
    """Convert OpenAI-style messages into Gemini REST (systemInstruction, contents)."""
    system_parts = []
    contents = []

    for msg in messages:
        role = msg.get("role", "user")
        content = str(msg.get("content", ""))

        if role == "system":
            system_parts.append(content)
        elif role == "assistant":
            contents.append({"role": "model", "parts": [{"text": content}]})
        else:
            contents.append({"role": "user", "parts": [{"text": content}]})

    if not contents:
        contents.append({"role": "user", "parts": [{"text": "Hello"}]})

    return "\n".join(system_parts).strip(), contents


def _build_gemini_payload(
    messages: list,
    temperature: float,
    max_tokens: int | None = None,
    response_format: dict | None = None,
) -> dict:
    system_instruction, contents = _convert_messages_for_gemini(messages)
    generation_config: dict = {"temperature": temperature}
    if max_tokens:
        generation_config["maxOutputTokens"] = max_tokens
    if response_format and response_format.get("type") == "json_object":
        generation_config["responseMimeType"] = "application/json"

    payload: dict = {
        "contents": contents,
        "generationConfig": generation_config,
    }
    if system_instruction:
        payload["system_instruction"] = {"parts": [{"text": system_instruction}]}
    return payload


def _extract_gemini_text(data: dict) -> str:
    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini returned no candidates: {str(data)[:200]}")
    parts = candidates[0].get("content", {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
    if not text:
        raise RuntimeError("Gemini returned an empty response.")
    return text


def _call_gemini(
    messages: list,
    model: str,
    temperature: float,
    max_tokens: int | None,
    response_format: dict | None = None,
    timeout: int = 90,
) -> tuple[str, str]:
    api_key = _get_gemini_key()
    gemini_model = GEMINI_MODEL_MAP.get(model, settings.GEMINI_MODEL or "gemini-2.0-flash")
    url = f"{GEMINI_BASE_URL}/{gemini_model}:generateContent?key={api_key}"
    payload = _build_gemini_payload(messages, temperature, max_tokens, response_format)

    res = requests.post(url, json=payload, timeout=timeout)
    if res.status_code != 200:
        raise RuntimeError(f"Gemini API error (status {res.status_code}): {res.text[:250]}")
    return _extract_gemini_text(res.json()), gemini_model


def _call_openai(
    messages: list,
    model: str,
    temperature: float,
    max_tokens: int | None,
    response_format: dict | None = None,
    timeout: int = 90,
) -> tuple[str, str]:
    api_key = _get_openai_key()
    base_url = os.getenv("OPENAI_BASE_URL", settings.OPENAI_BASE_URL).rstrip("/")
    mini_model = os.getenv("OPENAI_MODEL_GPT4O_MINI", settings.OPENAI_MODEL_GPT4O_MINI)
    full_model = os.getenv("OPENAI_MODEL_GPT4O", settings.OPENAI_MODEL_GPT4O)
    routed_model = {
        "gpt-4.1-mini": mini_model,
        "gpt-4.1": full_model,
        "gpt-4o-mini": mini_model,
        "gpt-4o": full_model,
    }.get(model, model)

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    data: dict = {
        "model": routed_model,
        "messages": messages,
        "temperature": temperature,
    }
    if max_tokens:
        data["max_tokens"] = max_tokens
    if response_format:
        data["response_format"] = response_format

    res = requests.post(f"{base_url}/chat/completions", headers=headers, json=data, timeout=timeout)
    if res.status_code != 200:
        raise RuntimeError(f"OpenAI API error (status {res.status_code}): {res.text[:250]}")
    return res.json()["choices"][0]["message"]["content"], routed_model


def _execute_ai_chat(
    messages: list,
    model: str = "gpt-4.1-mini",
    temperature: float = 0.7,
    max_tokens: int | None = None,
    response_format: dict | None = None,
    timeout: int = 90,
) -> tuple[str, str, str]:
    """Returns (content, actual_provider, actual_model)."""
    errors: list[str] = []

    if _get_gemini_key():
        try:
            text, used_model = _call_gemini(messages, model, temperature, max_tokens, response_format, timeout)
            return text, "gemini", used_model
        except Exception as exc:
            print(f"[AI] Gemini failed: {exc}")
            errors.append(f"Gemini: {exc}")

    if _get_openai_key():
        try:
            text, used_model = _call_openai(messages, model, temperature, max_tokens, response_format, timeout)
            return text, "openai", used_model
        except Exception as exc:
            print(f"[AI] OpenAI failed: {exc}")
            errors.append(f"OpenAI: {exc}")

    if _demo_fallback_enabled():
        print("[AI] Falling back to Demo AI provider.")
        return generate_demo_response(messages, response_format=response_format), "demo", "speakcv-demo-v1"

    detail = "; ".join(errors) if errors else "No AI API keys configured (GEMINI_API_KEY / OPENAI_API_KEY)."
    raise RuntimeError(detail)


def call_ai_chat(
    messages: list,
    model: str = "gpt-4.1-mini",
    temperature: float = 0.7,
    max_tokens: int | None = None,
    response_format: dict | None = None,
    timeout: int = 90,
) -> str:
    content, _, _ = _execute_ai_chat(
        messages=messages,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        response_format=response_format,
        timeout=timeout,
    )
    return content


def call_ai_chat_with_meta(
    messages: list,
    model: str = "gpt-4.1-mini",
    temperature: float = 0.7,
    max_tokens: int | None = None,
    response_format: dict | None = None,
    timeout: int = 90,
) -> dict:
    started_at = time.time()
    content, provider, actual_model = _execute_ai_chat(
        messages=messages,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        response_format=response_format,
        timeout=timeout,
    )
    return {
        "content": content,
        "provider": provider,
        "model": actual_model,
        "latency_ms": int((time.time() - started_at) * 1000),
    }


def call_ai_chat_stream(
    messages: list,
    model: str = "gpt-4.1",
    temperature: float = 0.7,
    timeout: int = 90,
) -> Iterator[str]:
    """Yield text chunks: Gemini SSE -> OpenAI SSE -> Demo AI stream."""
    if _get_gemini_key():
        try:
            gemini_model = GEMINI_MODEL_MAP.get(model, settings.GEMINI_MODEL or "gemini-2.0-flash")
            url = f"{GEMINI_BASE_URL}/{gemini_model}:streamGenerateContent?alt=sse&key={_get_gemini_key()}"
            payload = _build_gemini_payload(messages, temperature=temperature)
            res = requests.post(url, json=payload, stream=True, timeout=timeout)
            if res.status_code == 200:
                emitted = False
                for raw_line in res.iter_lines():
                    if not raw_line:
                        continue
                    line = raw_line.decode("utf-8", errors="ignore")
                    if not line.startswith("data: "):
                        continue
                    try:
                        chunk_json = json.loads(line[6:].strip())
                        candidates = chunk_json.get("candidates") or []
                        if candidates:
                            parts = candidates[0].get("content", {}).get("parts") or []
                            for part in parts:
                                delta = part.get("text", "")
                                if delta:
                                    emitted = True
                                    yield delta
                    except json.JSONDecodeError:
                        continue
                if emitted:
                    return
            else:
                print(f"[AI] Gemini stream error ({res.status_code}): {res.text[:200]}")
        except Exception as exc:
            print(f"[AI] Gemini streaming failed: {exc}")

    if _get_openai_key():
        try:
            base_url = os.getenv("OPENAI_BASE_URL", settings.OPENAI_BASE_URL).rstrip("/")
            mini_model = os.getenv("OPENAI_MODEL_GPT4O_MINI", settings.OPENAI_MODEL_GPT4O_MINI)
            full_model = os.getenv("OPENAI_MODEL_GPT4O", settings.OPENAI_MODEL_GPT4O)
            routed_model = {
                "gpt-4.1-mini": mini_model,
                "gpt-4.1": full_model,
                "gpt-4o-mini": mini_model,
                "gpt-4o": full_model,
            }.get(model, model)
            headers = {
                "Authorization": f"Bearer {_get_openai_key()}",
                "Content-Type": "application/json",
            }
            data = {
                "model": routed_model,
                "messages": messages,
                "temperature": temperature,
                "stream": True,
            }
            res = requests.post(f"{base_url}/chat/completions", headers=headers, json=data, stream=True, timeout=timeout)
            if res.status_code == 200:
                for raw_line in res.iter_lines():
                    if not raw_line:
                        continue
                    line_text = raw_line.decode("utf-8", errors="ignore")
                    if line_text.startswith("data: ") and line_text != "data: [DONE]":
                        try:
                            chunk_data = json.loads(line_text[6:].strip())
                            choices = chunk_data.get("choices", [])
                            if choices:
                                delta = choices[0].get("delta", {}).get("content", "")
                                if delta:
                                    yield delta
                        except json.JSONDecodeError:
                            continue
                return
            print(f"[AI] OpenAI stream error ({res.status_code})")
        except Exception as exc:
            print(f"[AI] OpenAI streaming failed: {exc}")

    if _demo_fallback_enabled():
        yield from generate_demo_stream(messages)
        return

    yield "\n\n**Error:** No AI provider available. Please configure GEMINI_API_KEY or OPENAI_API_KEY."


__all__ = ["call_ai_chat", "call_ai_chat_stream", "call_ai_chat_with_meta"]
