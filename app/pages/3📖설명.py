"""pages/3_설명.py — 통합 방식 (라이트모드)"""
from __future__ import annotations
import streamlit as st
from ui import api_client as api
from ui.session import init_shared_session
from ui.styles import inject_css

st.set_page_config(page_title="복지 안내 AI · 정책 설명", page_icon="📖", layout="wide")
inject_css()
init_shared_session()

if "guide_messages" not in st.session_state:
    st.session_state.guide_messages = []

QUICK_QUESTIONS = [
    "기초생활수급자가 뭔가요?",
    "생계급여와 의료급여 차이는?",
    "소득인정액이 뭔가요?",
    "차상위계층 기준이 뭔가요?",
    "주거급여 신청 방법은?",
    "에너지바우처가 뭔가요?",
]
QUICK_POLICIES = {
    "생계급여":     "생계급여가 뭔지, 얼마나 받을 수 있는지 알려줘",
    "의료급여":     "의료급여 1종 2종 차이와 혜택을 쉽게 설명해줘",
    "주거급여":     "주거급여가 뭔지 쉽게 설명하고 신청 방법도 알려줘",
    "교육급여":     "교육급여 대상과 지원 금액을 쉽게 설명해줘",
    "에너지바우처": "에너지바우처가 뭔지 누가 받을 수 있는지 알려줘",
    "문화누리카드": "문화누리카드가 뭔지 어디서 쓸 수 있는지 알려줘",
}

st.title("📖 정책 설명")
st.caption("어려운 복지 용어나 정책 내용을 쉽게 설명해 드려요. 공문서 사진을 올려도 됩니다.")
st.markdown("---")

# 사이드바: 빠른 질문
with st.sidebar:
    st.markdown("**💡 자주 묻는 질문**")
    for q in QUICK_QUESTIONS:
        if st.button(q, key=f"qq_{q}", use_container_width=True):
            st.session_state["guide_prefill"] = q; st.rerun()
    st.markdown("---")
    if st.button("🗑️ 대화 초기화", use_container_width=True):
        st.session_state.guide_messages = []
        st.session_state.pop("guide_prefill", None); st.rerun()

chat_col, img_col = st.columns([1.8, 1], gap="large")

with chat_col:
    st.markdown('<div class="section-header">💬 질문하기</div>', unsafe_allow_html=True)

    if not st.session_state.guide_messages:
        with st.chat_message("assistant"):
            st.markdown(
                "안녕하세요! 📖 정책 설명 서비스입니다.\n\n"
                "복지 혜택이나 용어에 대해 궁금한 점을 물어보세요.\n"
                "왼쪽 **빠른 질문** 버튼을 눌러도 됩니다. "
                "📎 오른쪽에서 **공문서 사진**을 올릴 수도 있어요!"
            )

    for msg in st.session_state.guide_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prefill    = st.session_state.pop("guide_prefill", "")
    prompt     = st.chat_input("복지 용어나 정책에 대해 질문하세요...", key="guide_input")
    user_input = prefill or prompt

    if user_input:
        st.session_state.guide_messages.append({"role":"user","content":user_input})
        with st.chat_message("user"):
            st.markdown(user_input)
        with st.chat_message("assistant"):
            with st.spinner("설명 작성 중..."):
                try:
                    answer = api.guide_text(question=user_input)
                    st.markdown(answer)
                    st.session_state.guide_messages.append({"role":"assistant","content":answer})
                except Exception as e:
                    err = f"⚠️ 오류: {e}"
                    st.error(err)
                    st.session_state.guide_messages.append({"role":"assistant","content":err})
        st.rerun()

with img_col:
    st.markdown('<div class="section-header">📎 공문서 사진 설명</div>', unsafe_allow_html=True)
    st.caption("공문서나 안내문 사진을 올리면 내용을 쉽게 설명해 드려요.")

    uploaded = st.file_uploader("이미지 업로드 (jpg, png, webp)",
                                type=["jpg","jpeg","png","webp"],
                                key="guide_up", label_visibility="collapsed")
    img_q = st.text_input("사진에 대한 질문 (선택)",
                          placeholder="예) 이 서류가 무슨 내용인가요?", key="guide_img_q")

    if uploaded:
        st.image(uploaded, caption="업로드된 이미지", use_container_width=True)
        if st.button("📖 이 문서 설명해주세요", use_container_width=True, type="primary"):
            question = img_q or "이 문서 내용을 쉽게 설명해주세요."
            user_msg = f"📎 *{uploaded.name}* 업로드\n\n{question}"
            st.session_state.guide_messages.append({"role":"user","content":user_msg})
            with st.spinner("이미지 분석 중..."):
                try:
                    answer = api.guide_image(
                        image_bytes=uploaded.read(),
                        filename=uploaded.name,
                        question=question,
                    )
                    st.markdown("---")
                    st.markdown("### 📋 설명 결과")
                    st.markdown(answer)
                    st.session_state.guide_messages.append({"role":"assistant","content":answer})
                except Exception as e:
                    st.error(str(e))

    st.markdown("---")
    st.markdown("**📚 주요 정책 바로 설명 보기**")
    for label, question in QUICK_POLICIES.items():
        if st.button(f"📌 {label}", key=f"pol_{label}", use_container_width=True):
            st.session_state["guide_prefill"] = question; st.rerun()
