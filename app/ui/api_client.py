"""
api_client.py

FastAPI 백엔드와 HTTP로 통신하는 클라이언트.

URL 설정 방법 (우선순위 순):
  1. .streamlit/secrets.toml  →  [api] base_url = "http://..."
  2. 환경변수                 →  AGENT_BASE_URL=http://...
  3. 기본값                   →  https://chatbotservice-982810013300.asia-northeast3.run.app
"""

from __future__ import annotations

import os
import requests
import streamlit as st

TIMEOUT = 60


# ── URL 설정 ──────────────────────────────────────────────────────────

def get_base_url() -> str:
    try:
        return st.secrets["api"]["base_url"].rstrip("/")
    except Exception:
        return os.environ.get("AGENT_BASE_URL", "https://chatbotservice-982810013300.asia-northeast3.run.app").rstrip("/")


# ── 공통 요청 헬퍼 ────────────────────────────────────────────────────

def _post(endpoint: str, **kwargs) -> dict:
    url = get_base_url() + endpoint
    try:
        resp = requests.post(url, timeout=TIMEOUT, **kwargs)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            f"백엔드 서버에 연결할 수 없습니다.\n"
            f"서버가 실행 중인지 확인하세요: {get_base_url()}"
        )
    except requests.exceptions.Timeout:
        raise RuntimeError("서버 응답 시간이 초과됐습니다. 잠시 후 다시 시도해 주세요.")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(
            f"서버 오류 ({e.response.status_code}): {e.response.text[:200]}"
        )


# ── Orchestrator ──────────────────────────────────────────────────────

def chat(session_id: str, message: str) -> dict:
    """POST /chat → {"answer": str, "routed_agent": str}"""
    data = _post("/chat", json={"session_id": session_id, "message": message})
    return {"answer": data["answer"], "routed_agent": data["routed_agent"]}


def chat_image(session_id: str, message: str, image_bytes: bytes, filename: str = "image.jpg") -> dict:
    """POST /chat/image → {"answer": str, "routed_agent": str}"""
    data = _post(
        "/chat/image",
        data={"session_id": session_id, "message": message},
        files={"file": (filename, image_bytes, "image/jpeg")},
    )
    return {"answer": data["answer"], "routed_agent": data["routed_agent"]}


def reset_session(session_id: str) -> None:
    """POST /chat/reset"""
    try:
        _post("/chat/reset", json={"session_id": session_id})
    except Exception:
        pass


# ── Search Agent ──────────────────────────────────────────────────────

def search(query: str, user_condition: str | None = None) -> str:
    """POST /search → 단발성 검색"""
    data = _post("/search", json={
        "query":          query,
        "user_condition": user_condition,
    })
    return data["answer"]


def search_chat(session_id: str, message: str) -> str:
    """POST /search → 대화형 검색 (세션 유지)"""
    data = _post("/search", json={
        "query":      message,
        "session_id": session_id,
    })
    return data["answer"]


# ── Guide Agent ───────────────────────────────────────────────────────

def guide_text(
    question: str,
    context: str | None = None,
    session_id: str | None = None,
) -> str:
    """POST /guide/text"""
    data = _post("/guide/text", json={
        "question":   question,
        "context":    context,
        "session_id": session_id,
    })
    return data["answer"]


def guide_image(
    image_bytes: bytes,
    filename: str,
    question: str | None = None,
    session_id: str | None = None,
) -> str:
    """POST /guide/image"""
    form_data = {}
    if question:   form_data["question"]   = question
    if session_id: form_data["session_id"] = session_id
    data = _post(
        "/guide/image",
        data=form_data,
        files={"file": (filename, image_bytes, "image/jpeg")},
    )
    return data["answer"]


# ── Application Agent ─────────────────────────────────────────────────

def application_chat(session_id: str, message: str) -> str:
    """POST /application/chat"""
    data = _post("/application/chat", json={
        "session_id": session_id,
        "message":    message,
    })
    return data["answer"]


def application_verify(
    image_bytes: bytes,
    filename: str,
    session_id: str | None = None,
    question: str | None = None,
) -> str:
    """POST /application/verify"""
    form_data = {}
    if session_id: form_data["session_id"] = session_id
    if question:   form_data["question"]   = question
    data = _post(
        "/application/verify",
        data=form_data,
        files={"file": (filename, image_bytes, "image/jpeg")},
    )
    return data["answer"]
