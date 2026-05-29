"""
app/ui/api_client.py

FastAPI 백엔드(에이전트 서버)와 통신하는 HTTP 클라이언트.
BASE_URL 한 곳만 바꾸면 모든 페이지에 반영됩니다.
"""

from __future__ import annotations

import os
import streamlit as st
import requests

# ── 백엔드 URL ────────────────────────────────────────────────────────
# 환경변수 > .streamlit/secrets.toml > 기본값 순으로 읽습니다.
# secrets.toml 예시:
#   [api]
#   base_url = "https://your-agent-server.com"
def get_base_url() -> str:
    try:
        return st.secrets["api"]["base_url"].rstrip("/")
    except Exception:
        return os.environ.get("AGENT_BASE_URL", "http://localhost:8000").rstrip("/")


TIMEOUT = 60  # seconds


# ── 공통 요청 헬퍼 ───────────────────────────────────────────────────
def _post(endpoint: str, **kwargs) -> dict:
    url = get_base_url() + endpoint
    try:
        resp = requests.post(url, timeout=TIMEOUT, **kwargs)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        raise RuntimeError(f"서버에 연결할 수 없습니다. ({get_base_url()})")
    except requests.exceptions.Timeout:
        raise RuntimeError("서버 응답 시간이 초과되었습니다. 잠시 후 다시 시도해 주세요.")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"서버 오류: {e.response.status_code} {e.response.text[:200]}")


# ── Search Agent ─────────────────────────────────────────────────────
def search(query: str, user_condition: str | None = None) -> str:
    """POST /search → SearchAgent.search()"""
    data = _post("/search", json={"query": query, "user_condition": user_condition})
    return data["answer"]


# ── Helper Agent ─────────────────────────────────────────────────────
def helper_guide(query: str, benefit_name: str | None = None) -> str:
    """POST /helper → HelperAgent.guide_documents() (단발성)"""
    data = _post("/helper", json={"query": query, "benefit_name": benefit_name})
    return data["answer"]


def helper_chat(session_id: str, message: str) -> str:
    """POST /helper/chat → HelperAgent.chat() (단계별 대화)"""
    data = _post("/helper/chat", json={"session_id": session_id, "message": message})
    return data["answer"]


def helper_verify(
    image_bytes: bytes,
    filename: str,
    policy_name: str | None = None,
    question: str | None = None,
) -> str:
    """POST /helper/verify → HelperAgent.verify_document_image()"""
    files  = {"file": (filename, image_bytes, "image/jpeg")}
    data   = {}
    if policy_name:
        data["policy_name"] = policy_name
    if question:
        data["question"] = question
    result = _post("/helper/verify", files=files, data=data)
    return result["answer"]


# ── Guide Agent ──────────────────────────────────────────────────────
def guide_text(question: str, context: str | None = None) -> str:
    """POST /guide/text → GuideAgent.explain_text()"""
    data = _post("/guide/text", json={"question": question, "context": context})
    return data["answer"]


def guide_image(
    image_bytes: bytes,
    filename: str,
    question: str | None = None,
) -> str:
    """POST /guide/image → GuideAgent.explain_image()"""
    files  = {"file": (filename, image_bytes, "image/jpeg")}
    data   = {}
    if question:
        data["question"] = question
    result = _post("/guide/image", files=files, data=data)
    return result["answer"]


# ── Orchestrator ─────────────────────────────────────────────────────
def chat(session_id: str, message: str) -> dict:
    """POST /chat → OrchestratorAgent.chat()  →  {"answer", "routed_agent"}"""
    data = _post("/chat", json={"session_id": session_id, "message": message})
    return {"answer": data["answer"], "routed_agent": data["routed_agent"]}


def reset_session(session_id: str) -> None:
    """POST /chat/reset"""
    try:
        _post("/chat/reset", json={"session_id": session_id})
    except Exception:
        pass  # 리셋 실패는 무시