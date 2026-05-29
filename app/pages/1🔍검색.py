"""pages/1_검색.py — 통합 방식 (라이트모드)"""
from __future__ import annotations
import streamlit as st
from ui import api_client as api
from ui.session import (
    SEARCH_RESULTS, add_policy, get_profile, get_selected_policies,
    init_shared_session, profile_summary, profile_to_query,
)
from ui.styles import inject_css

st.set_page_config(page_title="복지 안내 AI · 혜택 검색", page_icon="🔍", layout="wide")
inject_css()
init_shared_session()

CATEGORIES = {
    "생활비 지원":  "생계 생활비",
    "의료 지원":    "의료 건강",
    "주거 지원":    "주거 임대",
    "교육·장학금":  "교육 장학금 학비",
    "에너지 지원":  "에너지 전기 가스",
    "문화·통신":    "문화 통신 요금",
    "자립 지원":    "자립 자립준비청년",
    "아동·청소년":  "아동 청소년 소년소녀",
}

profile    = get_profile()
filter_col, result_col = st.columns([1, 1.8], gap="large")

# ══ 왼쪽: 조건 설정 ═══════════════════════════════════════════════════
with filter_col:
    st.markdown('<div class="section-header">⚙️ 검색 조건</div>', unsafe_allow_html=True)

    if profile.get("age"):
        from app.ui.session import profile_summary
        st.markdown(f"""
<div class="profile-box" style="padding:12px 16px;">
    <div style="font-size:12px;color:#7a7f99;margin-bottom:3px;">📌 현재 내 정보</div>
    <div style="font-size:14px;color:#1a1d2e;font-weight:600;">{profile_summary(profile)}</div>
</div>""", unsafe_allow_html=True)
    else:
        st.warning("홈에서 개인 정보를 먼저 입력하면 더 정확한 결과를 얻을 수 있어요.")
        st.page_link("🏠Home.py", label="✏️ 정보 입력하러 가기")

    st.markdown("---")
    st.markdown("**카테고리 선택** *(복수 선택 가능)*")
    selected_cats = []
    cols2 = st.columns(2)
    for i, label in enumerate(CATEGORIES):
        with cols2[i % 2]:
            if st.checkbox(label, key=f"cat_{label}"):
                selected_cats.append(label)

    st.markdown("---")
    st.markdown("**직접 검색어 입력** *(선택)*")
    custom_query = st.text_input("", placeholder="예) 65세 노인 혼자 사는 경우",
                                 label_visibility="collapsed")

    # 대화형 검색 세션 ID
    search_session = "search_page_user"

    st.markdown("---")
    col_a, col_b = st.columns(2)
    with col_a:
        search_clicked = st.button("🔍 검색하기", use_container_width=True, type="primary")
    with col_b:
        if st.button("🔄 초기화", use_container_width=True):
            st.session_state[SEARCH_RESULTS] = ""; st.rerun()

# ── 검색 실행 ──────────────────────────────────────────────────────────
if search_clicked:
    base_query = profile_to_query(profile)
    cat_kw     = " ".join(CATEGORIES[c] for c in selected_cats if c in CATEGORIES)
    full_query = " ".join(filter(None, [base_query, cat_kw, custom_query])).strip()                  or "기초생활수급자 복지 혜택"
    user_cond  = base_query if profile.get("age") else None

    with result_col:
        with st.spinner("혜택을 검색하는 중..."):
            try:
                answer = api.search(query=full_query, user_condition=user_cond)
                st.session_state[SEARCH_RESULTS] = answer
            except Exception as e:
                st.error(str(e))

# ══ 오른쪽: 검색 결과 ══════════════════════════════════════════════════
with result_col:
    st.markdown('<div class="section-header">📋 검색 결과</div>', unsafe_allow_html=True)
    result = st.session_state.get(SEARCH_RESULTS, "")

    if not result:
        st.markdown("""
<div style="text-align:center;padding:60px 20px;color:#b0b4c8;">
    <div style="font-size:44px;margin-bottom:10px;">🔍</div>
    <div style="font-size:15px;">조건을 선택하고 검색하면 혜택이 표시됩니다.</div>
</div>""", unsafe_allow_html=True)
    else:
        st.markdown(result)
        st.markdown("---")
        st.markdown('<div class="section-header">📌 정책 직접 추가</div>', unsafe_allow_html=True)
        st.caption("관심 있는 정책을 목록에 추가할 수 있어요.")

        with st.expander("🗂️ 내장 정책 목록에서 직접 선택", expanded=False):
            try:
                from app.data.data_loader import load_all_policies, search_policies
                all_pol = load_all_policies(use_api=False)
                base_q  = profile_to_query(profile)
                cat_kw2 = " ".join(CATEGORIES.get(c,"") for c in selected_cats)
                kw_list = list(filter(None, [cat_kw2, custom_query, base_q]))
                kw      = kw_list[0].split()[0] if kw_list else "기초"
                matched = search_policies(kw, all_pol)[:10]

                if not matched:
                    st.info("검색 조건에 맞는 내장 정책이 없습니다.")
                else:
                    already = {p.get("정책명") for p in get_selected_policies()}
                    for pol in matched:
                        pname   = pol.get("정책명","")
                        ptarget = pol.get("지원대상","")
                        pcls    = pol.get("정책분류","")
                        ptype   = pol.get("지원형태","")
                        brief   = pol.get("내용","")[:80] + ("..." if len(pol.get("내용",""))>80 else "")
                        purl    = pol.get("url","")
                        tc = "badge-orange" if "소년소녀" in ptarget else "badge-blue"
                        tl = "소년소녀가장" if "소년소녀" in ptarget else "기초수급"

                        with st.container(border=True):
                            ic, bc = st.columns([4,1])
                            with ic:
                                st.markdown(f"""
<span class="badge {tc}">{tl}</span>
<span class="badge badge-gray">{pcls}</span>
<span class="badge badge-purple">{ptype}</span>
<div class="policy-title" style="margin-top:5px;">{pname}</div>
<div class="policy-meta">{pol.get("기관","")}</div>
<div class="policy-desc">{brief}</div>""", unsafe_allow_html=True)
                                if purl: st.markdown(f"[🔗 자세히 보기]({purl})")
                            with bc:
                                if pname in already:
                                    st.markdown('<span class="badge badge-green">✓ 추가됨</span>',
                                                unsafe_allow_html=True)
                                elif st.button("➕ 추가", key=f"add_{pname}"):
                                    if add_policy(pol):
                                        st.success(f"'{pname}' 추가됨!")
                                        st.rerun()
            except Exception as e:
                st.error(f"정책 목록 로드 실패: {e}")
