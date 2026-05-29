"""
홈.py  — 개인정보 입력 + 선택 정책 대시보드 (라이트모드 / URL 연결)
"""
import streamlit as st
from ui.session import (
    SELECTED_POLICIES, USER_PROFILE,
    get_profile, get_selected_policies,
    init_shared_session, profile_summary, remove_policy,
)
from ui.styles import inject_css

st.set_page_config(page_title="복지 안내 AI · 홈", page_icon="🏠", layout="wide")
inject_css()
init_shared_session()


st.title("🏠 내 정보 관리")
st.caption("개인 정보를 입력하면 나에게 맞는 혜택을 더 정확하게 찾아드릴 수 있어요.")
st.markdown("---")

profile = get_profile()
left_col, right_col = st.columns([1.1, 0.9], gap="large")

# ══ 왼쪽: 입력 폼 ══════════════════════════════════════════════════════
with left_col:
    st.markdown('<div class="section-header">✏️ 개인 정보 입력</div>', unsafe_allow_html=True)

    with st.form("profile_form", border=True):
        st.markdown("**기본 정보**")
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("이름 (선택)", value=profile.get("name",""), placeholder="홍길동")
        with c2:
            age  = st.text_input("나이 *", value=profile.get("age",""), placeholder="예) 67")

        c3, c4 = st.columns(2)
        HH_OPTS = ["", "1인 가구", "2인 가구", "3인 가구", "4인 이상 가구"]
        IN_OPTS = ["", "기초생활수급자", "차상위계층", "일반 저소득"]
        with c3:
            household    = st.selectbox("가구 구성 *", HH_OPTS,
                index=HH_OPTS.index(profile.get("household","") or ""))
        with c4:
            income_level = st.selectbox("소득 수준 *", IN_OPTS,
                index=IN_OPTS.index(profile.get("income_level","") or ""))

        region = st.text_input("거주 지역", value=profile.get("region",""),
                               placeholder="예) 서울 강북구, 경기 수원시")
        st.markdown("---")
        st.markdown("**건강 및 특이 사항** *(해당 항목 모두 선택)*")

        HEALTH_OPTS  = ["장애인","만성질환자","임산부","노인(65세 이상)","영유아 자녀 있음"]
        SPECIAL_OPTS = ["소년소녀가장","한부모 가정","조손 가정","다문화 가정","탈북민"]

        c5, c6 = st.columns(2)
        with c5:
            st.markdown("*건강 상태*")
            health_sel = [o for o in HEALTH_OPTS
                          if st.checkbox(o, value=o in profile.get("health",[]), key=f"h_{o}")]
        with c6:
            st.markdown("*가정 유형*")
            special_sel = [o for o in SPECIAL_OPTS
                           if st.checkbox(o, value=o in profile.get("special",[]), key=f"s_{o}")]

        st.markdown("---")
        memo = st.text_area("기타 상황 메모 (선택)", value=profile.get("memo",""), height=80,
                            placeholder="예) 지체장애 3급, 자녀 2명 재학 중, 월세 거주")
        submitted = st.form_submit_button("💾 정보 저장", use_container_width=True, type="primary")

    if submitted:
        if not age or not household or not income_level:
            st.error("나이, 가구 구성, 소득 수준은 필수 항목입니다.")
        else:
            st.session_state[USER_PROFILE] = dict(
                name=name.strip(), age=age.strip(), household=household,
                income_level=income_level, health=health_sel, special=special_sel,
                region=region.strip(), memo=memo.strip(),
            )
            st.success("✅ 저장됐습니다! 검색 페이지에서 맞춤 혜택을 찾아보세요.")
            st.balloons()

# ══ 오른쪽: 프로필 요약 + 선택 정책 ════════════════════════════════════
with right_col:
    st.markdown('<div class="section-header">👤 내 프로필 요약</div>', unsafe_allow_html=True)
    p = get_profile()

    if not p.get("age"):
        st.info("왼쪽 폼에 정보를 입력하고 저장하면 여기에 요약이 표시됩니다.")
    else:
        badges = ""
        if p.get("income_level"):
            badges += f'<span class="badge badge-blue">{p["income_level"]}</span>'
        if p.get("household"):
            badges += f'<span class="badge badge-gray">{p["household"]}</span>'
        for h in p.get("health", []):
            badges += f'<span class="badge badge-green">{h}</span>'
        for s in p.get("special", []):
            badges += f'<span class="badge badge-orange">{s}</span>'

        st.markdown(f"""
<div class="profile-box">
    <div class="profile-name">👤 {p.get("name") or "이름 미입력"} {p.get("age","")}세</div>
    <div class="profile-item">📍 {p.get("region") or "지역 미입력"}</div>
    <div style="margin:8px 0;">{badges}</div>
    {'<div class="profile-item">📝 ' + p["memo"] + '</div>' if p.get("memo") else ""}
</div>""", unsafe_allow_html=True)
        st.page_link("pages/검색.py", label="🔍 내 조건으로 혜택 검색하기", use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="section-header">📋 선택한 정책 목록</div>', unsafe_allow_html=True)

    selected = get_selected_policies()
    if not selected:
        st.info("검색 페이지에서 관심 있는 정책을 선택하면 여기에 모입니다.")
        st.page_link("pages/1🔍검색.py", label="🔍 혜택 검색하러 가기", use_container_width=True)
    else:
        st.caption(f"총 **{len(selected)}개** 정책을 선택했습니다.")
        for pol in selected:
            pname   = pol.get("정책명","")
            ptarget = pol.get("지원대상","")
            pcls    = pol.get("정책분류","")
            ptype   = pol.get("지원형태","")
            purl    = pol.get("url","")
            brief   = pol.get("내용","")[:60] + ("..." if len(pol.get("내용","")) > 60 else "")
            tc = "badge-orange" if "소년소녀" in ptarget else "badge-blue"
            tl = "소년소녀가장" if "소년소녀" in ptarget else "기초수급"

            with st.container(border=True):
                ci, cd = st.columns([5,1])
                with ci:
                    st.markdown(f"""
<span class="badge {tc}">{tl}</span>
<span class="badge badge-gray">{pcls}</span>
<span class="badge badge-purple">{ptype}</span>
<div class="policy-title" style="margin-top:6px;">{pname}</div>
<div class="policy-meta">{pol.get("기관","")}</div>
<div class="policy-desc">{brief}</div>""", unsafe_allow_html=True)
                    if purl:
                        st.markdown(f"[🔗 자세히 보기]({purl})")
                with cd:
                    if st.button("✕", key=f"del_{pname}", help="제거"):
                        remove_policy(pname); st.rerun()

        st.markdown("---")
        st.page_link("pages/확인.py", label="📁 서류 준비하러 가기", use_container_width=True)
        if st.button("🗑️ 목록 전체 비우기", use_container_width=True):
            st.session_state[SELECTED_POLICIES] = []; st.rerun()
