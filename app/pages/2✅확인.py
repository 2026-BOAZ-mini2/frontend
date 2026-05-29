"""
pages/확인.py  — HelperAgent URL 연결 버전 (라이트모드)
"""
from __future__ import annotations
import streamlit as st
import api_client as api
from session import (
    get_selected_policies, init_shared_session, remove_policy,
)
from styles import inject_css

st.set_page_config(page_title="복지 안내 AI · 서류 확인", page_icon="📁", layout="wide")
inject_css()
init_shared_session()

# ── 페이지 전용 세션 ──────────────────────────────────────────────────
for k, v in [("helper_active_policy", None),
             ("helper_messages", []),
             ("helper_session_id", "confirm_user")]:
    if k not in st.session_state:
        st.session_state[k] = v


st.title("📁 서류 확인 · 준비")
st.caption("선택한 정책의 신청 서류를 단계별로 준비할 수 있어요.")
st.markdown("---")

selected_policies = get_selected_policies()
list_col, chat_col = st.columns([1, 1.8], gap="large")

# ══ 왼쪽: 정책 목록 ════════════════════════════════════════════════════
with list_col:
    st.markdown('<div class="section-header">📋 선택한 정책 목록</div>', unsafe_allow_html=True)

    if not selected_policies:
        st.info("아직 선택한 정책이 없어요.")
        st.page_link("pages/1🔍검색.py", label="🔍 혜택 검색하러 가기", use_container_width=True)
    else:
        st.caption(f"총 **{len(selected_policies)}개** · 클릭해서 서류 준비를 시작하세요")
        for pol in selected_policies:
            pname    = pol.get("정책명","")
            ptarget  = pol.get("지원대상","")
            pcls     = pol.get("정책분류","")
            pdocs    = pol.get("제출서류","")
            is_active = (st.session_state.helper_active_policy == pname)
            tc = "badge-orange" if "소년소녀" in ptarget else "badge-blue"
            tl = "소년소녀가장" if "소년소녀" in ptarget else "기초수급"
            active_border = "border:1.5px solid #4f6ef7;" if is_active else ""

            st.markdown(f"""
<div class="policy-card" style="{active_border}">
    <span class="badge {tc}">{tl}</span>
    <span class="badge badge-gray">{pcls}</span>
    {'<span class="badge badge-green">▶ 진행중</span>' if is_active else ''}
    <div class="policy-title" style="margin-top:6px;">{pname}</div>
    <div class="policy-meta">{pol.get("기관","")}</div>
    {'<div class="policy-desc" style="margin-top:3px;">📄 ' + pdocs[:55] + ("..." if len(pdocs)>55 else "") + '</div>' if pdocs else ''}
</div>""", unsafe_allow_html=True)

            b1, b2 = st.columns([3,1])
            with b1:
                btn_label = "▶ 계속 진행" if is_active else "📋 서류 준비 시작"
                if st.button(btn_label, key=f"start_{pname}", use_container_width=True,
                             type="primary" if is_active else "secondary"):
                    if st.session_state.helper_active_policy != pname:
                        # 새 정책 시작 — 기존 세션 리셋
                        api.helper_chat(st.session_state.helper_session_id, "처음")
                        st.session_state.helper_messages = []
                        st.session_state.helper_active_policy = pname
                        with st.spinner("준비 중..."):
                            try:
                                answer = api.helper_chat(
                                    st.session_state.helper_session_id, pname)
                                st.session_state.helper_messages.append(
                                    {"role":"assistant","content":answer})
                            except Exception as e:
                                st.error(str(e))
                    st.rerun()
            with b2:
                if st.button("✕", key=f"rem_{pname}", help="목록에서 제거"):
                    if st.session_state.helper_active_policy == pname:
                        st.session_state.helper_active_policy = None
                        st.session_state.helper_messages = []
                    remove_policy(pname); st.rerun()

# ══ 오른쪽: 채팅 + 서류 검증 ══════════════════════════════════════════
with chat_col:
    active = st.session_state.helper_active_policy

    if not active:
        st.markdown("""
<div style="text-align:center;padding:60px 20px;color:#b0b4c8;">
    <div style="font-size:44px;margin-bottom:10px;">📁</div>
    <div style="font-size:15px;">왼쪽에서 정책을 선택하면 서류 준비를 안내해 드려요.</div>
</div>""", unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="section-header">📋 {active} · 서류 준비</div>',
                    unsafe_allow_html=True)
        tab_chat, tab_verify = st.tabs(["💬 단계별 안내", "📎 서류 이미지 검증"])

        # ── 탭1: 단계별 채팅 ────────────────────────────────────────────
        with tab_chat:
            with st.container(height=430):
                if not st.session_state.helper_messages:
                    st.info("왼쪽에서 정책을 선택하면 안내가 시작됩니다.")
                for msg in st.session_state.helper_messages:
                    with st.chat_message(msg["role"]):
                        st.markdown(msg["content"])

            # 빠른 버튼
            qb = st.columns(4)
            for col, (cmd, icon) in zip(qb, [("완료","✅"),("건너뛰기","⏭"),("전체 보기","📋"),("처음으로","🔄")]):
                with col:
                    if st.button(f"{icon} {cmd}", key=f"q_{cmd}", use_container_width=True):
                        st.session_state.helper_messages.append({"role":"user","content":cmd})
                        with st.spinner("처리 중..."):
                            try:
                                answer = api.helper_chat(st.session_state.helper_session_id, cmd)
                            except Exception as e:
                                answer = f"⚠️ 오류: {e}"
                        if cmd == "처음으로":
                            st.session_state.helper_active_policy = None
                            st.session_state.helper_messages = []
                        else:
                            st.session_state.helper_messages.append({"role":"assistant","content":answer})
                        st.rerun()

            if prompt := st.chat_input("답변 또는 명령을 입력하세요... (완료 / 건너뛰기 / 서류 목록)"):
                st.session_state.helper_messages.append({"role":"user","content":prompt})
                with st.spinner("처리 중..."):
                    try:
                        answer = api.helper_chat(st.session_state.helper_session_id, prompt)
                    except Exception as e:
                        answer = f"⚠️ 오류: {e}"
                if prompt.lower() in ("처음","reset","다시","초기화"):
                    st.session_state.helper_active_policy = None
                    st.session_state.helper_messages = []
                else:
                    st.session_state.helper_messages.append({"role":"assistant","content":answer})
                st.rerun()

        # ── 탭2: 서류 이미지 검증 ───────────────────────────────────────
        with tab_verify:
            st.markdown(f"**{active}** 신청에 필요한 서류 사진을 올려주세요.")
            st.caption("서류가 맞는지, 올바르게 발급/작성됐는지 확인해 드려요.")

            uploaded = st.file_uploader("서류 이미지 (jpg, png, webp)",
                                        type=["jpg","jpeg","png","webp"], key="verify_up")
            extra_q  = st.text_input("추가 질문 (선택)",
                                     placeholder="예) 이 서류가 생계급여 신청에 맞나요?")

            if uploaded:
                st.image(uploaded, caption="업로드된 서류", use_container_width=True)
                if st.button("🔍 서류 검증하기", use_container_width=True, type="primary"):
                    with st.spinner("서류를 분석하는 중..."):
                        try:
                            result = api.helper_verify(
                                image_bytes=uploaded.read(),
                                filename=uploaded.name,
                                policy_name=active,
                                question=extra_q or None,
                            )
                            st.markdown("---")
                            st.markdown("### 🔍 검증 결과")
                            st.markdown(result)
                            st.session_state.helper_messages += [
                                {"role":"user",      "content":f"📎 서류 이미지 업로드 ({uploaded.name})"},
                                {"role":"assistant", "content":result},
                            ]
                        except Exception as e:
                            st.error(str(e))