"""
app/ui/styles.py

전 페이지 공통 CSS — 라이트 모드.
"""

COMMON_CSS = """
<style>
    /* ── 전체 배경 ── */
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #ffffff !important;
    }
    [data-testid="stSidebar"] {
        background-color: #f8f9fb !important;
        border-right: 1px solid #e8eaf0;
    }
    [data-testid="stHeader"] {
        background-color: #ffffff !important;
    }

    /* ── 폴리시 카드 ── */
    .policy-card {
        background: #ffffff;
        border: 1px solid #e2e6f0;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 10px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .policy-card:hover {
        border-color: #4f6ef7;
        box-shadow: 0 2px 8px rgba(79,110,247,0.12);
    }
    .policy-title {
        font-size: 15px;
        font-weight: 700;
        color: #1a1d2e;
        margin-bottom: 3px;
    }
    .policy-meta {
        font-size: 12px;
        color: #7a7f99;
        margin-bottom: 5px;
    }
    .policy-desc {
        font-size: 13px;
        color: #4a5068;
        line-height: 1.55;
    }

    /* ── 뱃지 ── */
    .badge {
        display: inline-block;
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 11px;
        font-weight: 600;
        margin-right: 4px;
    }
    .badge-blue   { background:#eff4ff; border:1px solid #b3c8ff; color:#3b6ef7; }
    .badge-green  { background:#effaf3; border:1px solid #a8e6c0; color:#1a8f4a; }
    .badge-orange { background:#fff4ec; border:1px solid #ffc99a; color:#d96b16; }
    .badge-purple { background:#f5f0ff; border:1px solid #cbb8ff; color:#6b3fd4; }
    .badge-gray   { background:#f4f5f8; border:1px solid #d0d4e0; color:#5a6080; }

    /* ── 프로필 박스 ── */
    .profile-box {
        background: #f8f9fb;
        border: 1px solid #e2e6f0;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
    }
    .profile-name {
        font-size: 19px;
        font-weight: 700;
        color: #1a1d2e;
        margin-bottom: 6px;
    }
    .profile-item {
        font-size: 13px;
        color: #4a5068;
        margin: 3px 0;
    }

    /* ── 버튼 ── */
    .stButton > button {
        border-radius: 8px;
        border: 1px solid #d0d4e8;
        background: #ffffff;
        color: #2d3250;
        font-size: 14px;
        transition: all 0.15s ease;
    }
    .stButton > button:hover {
        border-color: #4f6ef7;
        color: #4f6ef7;
        background: #f0f4ff;
        transform: translateY(-1px);
        box-shadow: 0 2px 6px rgba(79,110,247,0.15);
    }

    /* ── 섹션 헤더 ── */
    .section-header {
        font-size: 17px;
        font-weight: 700;
        color: #1a1d2e;
        border-left: 3px solid #4f6ef7;
        padding-left: 10px;
        margin: 20px 0 12px 0;
    }

    /* ── 스텝 바 ── */
    .step-bar {
        background: #f8f9fb;
        border: 1px solid #e2e6f0;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 12px;
        font-size: 14px;
        color: #4a5068;
    }

    /* ── 채팅 메시지 ── */
    [data-testid="stChatMessage"] {
        background: #f8f9fb !important;
        border-radius: 10px !important;
        border: 1px solid #e8eaf0 !important;
        margin-bottom: 8px !important;
    }

    /* ── 입력창 ── */
    .stTextInput > div > input,
    .stTextArea > div > textarea,
    .stSelectbox > div > div {
        background: #ffffff !important;
        border: 1px solid #d0d4e8 !important;
        color: #1a1d2e !important;
        border-radius: 8px !important;
    }
    .stTextInput > div > input:focus,
    .stTextArea > div > textarea:focus {
        border-color: #4f6ef7 !important;
        box-shadow: 0 0 0 2px rgba(79,110,247,0.12) !important;
    }

    /* ── 일반 텍스트 ── */
    p, li, span, div { color: #2d3250; }
    h1, h2, h3 { color: #1a1d2e !important; }
    .stCaption { color: #7a7f99 !important; }
</style>
"""

def inject_css() -> None:
    import streamlit as st
    st.markdown(COMMON_CSS, unsafe_allow_html=True)