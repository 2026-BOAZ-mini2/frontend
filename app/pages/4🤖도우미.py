"""
pages/챗봇.py  — OrchestratorAgent URL 연결 버전 (라이트모드)
"""
from __future__ import annotations
import streamlit as st
import api_client as api
from session import init_shared_session
from styles import inject_css

st.set_page_config(page_title="복지 안내 AI · 챗봇", page_icon="🤖", layout="centered")
inject_css()
init_shared_session()

AGENT_BADGE = {
    "guide":  '<span class="badge badge-green">📖 Guide</span>',
    "search": '<span class="badge badge-blue">🔍 Search</span>',
    "helper": '<span class="badge badge-orange">📁 Helper</span>',
}
MODE_ICONS = {"search":"🔍","helper":"📁","guide":"📖"}
MODE_DESC  = {"search":"받을 수 있는 혜택 찾기","helper":"신청 서류 준비 도우미","guide":"혜택·정책 내용 설명"}

for k, v in [("chat_messages",[]), ("chat_mode",None), ("chat_session","chatbot_user")]:
    if k not in st.session_state:
        st.session_state[k] = v

st.title("🤖 AI 챗봇")

if not st.session_state.chat_messages:
    with st.chat_message("assistant"):
        st.markdown("안녕하세요! 👋 복지 혜택 안내 AI입니다.\n\n아래 버튼으로 원하시는 서비스를 선택해 주세요.")

for msg in st.session_state.chat_messages:
    with st.chat_message(msg["role"]):
        if msg["role"]=="assistant" and msg.get("agent"):
            st.markdown(AGENT_BADGE.get(msg["agent"],""), unsafe_allow_html=True)
        st.markdown(msg["content"])

# ── 모드 선택 버튼 ──────────────────────────────────────────────────────
if st.session_state.chat_mode is None:
    cols = st.columns(3)
    for col, mode in zip(cols, ["search","helper","guide"]):
        with col:
            if st.button(f"{MODE_ICONS[mode]}\n**{MODE_DESC[mode]}**",
                         key=f"btn_{mode}", use_container_width=True):
                st.session_state.chat_mode = mode
                icon = MODE_ICONS[mode]
                st.session_state.chat_messages.append({"role":"user","content":f"{icon} {MODE_DESC[mode]} 모드 선택"})

                greet = {
                    "search": "🔍 **혜택 검색 모드**입니다!\n\n나이, 가족 구성, 소득 수준 등을 알려주시면 받을 수 있는 혜택을 찾아드릴게요.",
                    "helper": "📁 **서류 준비 도우미 모드**입니다!\n\n신청하고 싶은 복지 서비스 이름을 입력해 주세요.\n예) 생계급여, 의료급여, 주거급여",
                    "guide":  "📖 **정책 안내 모드**입니다!\n\n궁금한 복지 혜택이나 정책에 대해 물어보세요.",
                }[mode]
                st.session_state.chat_messages.append({"role":"assistant","content":greet,"agent":mode})
                st.rerun()

else:
    mode = st.session_state.chat_mode

    # 이미지 업로드 (guide / helper)
    if mode in ("guide","helper"):
        with st.expander("📎 서류·공문서 사진 첨부", expanded=False):
            uploaded = st.file_uploader("이미지 파일 (jpg, png, webp)",
                                        type=["jpg","jpeg","png","webp"], key="chat_img")
            img_q = st.text_input("사진에 대한 질문 (선택)",
                                  placeholder="예) 이 서류가 생계급여 신청에 맞나요?", key="chat_img_q")
            if uploaded and st.button("📤 이 이미지로 질문하기", use_container_width=True):
                caption = img_q or "이 문서 내용을 설명해주세요."
                st.session_state.chat_messages.append(
                    {"role":"user","content":f"📎 *{uploaded.name}* 업로드\n\n{caption}"})
                with st.spinner("이미지 분석 중..."):
                    try:
                        if mode == "helper":
                            answer = api.helper_verify(uploaded.read(), uploaded.name, question=caption)
                            agent  = "helper"
                        else:
                            answer = api.guide_image(uploaded.read(), uploaded.name, question=caption)
                            agent  = "guide"
                        st.session_state.chat_messages.append(
                            {"role":"assistant","content":answer,"agent":agent})
                    except Exception as e:
                        st.session_state.chat_messages.append(
                            {"role":"assistant","content":f"⚠️ 오류: {e}"})
                st.rerun()

    placeholder = {"search":"나이, 가족 구성, 소득 수준 등을 알려주세요...",
                   "helper":"서비스 이름이나 질문을 입력하세요...",
                   "guide": "궁금한 혜택이나 용어를 입력하세요..."}.get(mode,"메시지 입력...")

    if prompt := st.chat_input(placeholder):
        st.session_state.chat_messages.append({"role":"user","content":prompt})
        with st.spinner("답변 생성 중..."):
            try:
                if mode == "helper":
                    answer = api.helper_chat(st.session_state.chat_session, prompt)
                    routed = "helper"
                else:
                    result = api.chat(st.session_state.chat_session, prompt)
                    answer = result["answer"]
                    routed = result["routed_agent"]
                st.session_state.chat_messages.append(
                    {"role":"assistant","content":answer,"agent":routed})
            except Exception as e:
                st.session_state.chat_messages.append(
                    {"role":"assistant","content":f"⚠️ 오류: {e}"})
        st.rerun()