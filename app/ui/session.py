"""
app/ui/session.py

모든 Streamlit 페이지에서 공유하는 세션 상태 정의 및 초기화.
각 페이지 상단에서 init_shared_session()을 호출하세요.
"""

from __future__ import annotations

import streamlit as st
import uuid


# ── 공유 세션 키 상수 ─────────────────────────────────────────────────
USER_PROFILE      = "user_profile"       # dict: 개인정보
SELECTED_POLICIES = "selected_policies"  # list[dict]: 선택된 정책들
SEARCH_RESULTS    = "search_results_raw" # list[dict]: 최근 검색 원본 결과


def init_shared_session() -> None:
    """
    전 페이지 공통 세션 상태 초기화.
    각 페이지 최상단에서 호출합니다.
    """
    defaults: dict = {
        "session_id": str(uuid.uuid4()),
        USER_PROFILE: {
            "name":          "",
            "age":           "",
            "household":     "",   # 1인/2인/3인 이상
            "income_level":  "",   # 기초수급자/차상위/일반
            "health":        [],   # 장애/만성질환/임산부 등
            "special":       [],   # 소년소녀가장/한부모/조손 등
            "region":        "",   # 거주 지역
            "memo":          "",   # 기타 메모
        },
        SELECTED_POLICIES: [],
        SEARCH_RESULTS:    [],
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def get_profile() -> dict:
    return st.session_state.get(USER_PROFILE, {})


def get_selected_policies() -> list[dict]:
    return st.session_state.get(SELECTED_POLICIES, [])


def add_policy(policy: dict) -> bool:
    """정책 추가. 이미 있으면 False 반환."""
    policies = st.session_state.setdefault(SELECTED_POLICIES, [])
    if any(p.get("id") == policy.get("id") and p.get("정책명") == policy.get("정책명")
           for p in policies):
        return False
    policies.append(policy)
    return True


def remove_policy(policy_name: str) -> None:
    policies = st.session_state.get(SELECTED_POLICIES, [])
    st.session_state[SELECTED_POLICIES] = [
        p for p in policies if p.get("정책명") != policy_name
    ]


def profile_to_query(profile: dict) -> str:
    """개인정보 dict → 검색 쿼리 문자열 변환."""
    parts = []
    if profile.get("age"):
        parts.append(f"{profile['age']}세")
    if profile.get("household"):
        parts.append(f"{profile['household']} 가구")
    if profile.get("income_level"):
        parts.append(profile["income_level"])
    if profile.get("health"):
        parts.extend(profile["health"])
    if profile.get("special"):
        parts.extend(profile["special"])
    if profile.get("region"):
        parts.append(profile["region"])
    if profile.get("memo"):
        parts.append(profile["memo"])
    return " ".join(parts) if parts else "기초생활수급자 복지 혜택"


def profile_summary(profile: dict) -> str:
    """개인정보 요약 한 줄 문자열."""
    parts = []
    if profile.get("name"):
        parts.append(profile["name"])
    if profile.get("age"):
        parts.append(f"{profile['age']}세")
    if profile.get("income_level"):
        parts.append(profile["income_level"])
    if profile.get("household"):
        parts.append(f"{profile['household']} 가구")
    return " · ".join(parts) if parts else "정보 미입력"
