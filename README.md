# 복지 혜택 안내 AI — Frontend (Streamlit)

기초생활수급자 및 소년소녀가장을 위한 복지 혜택 안내 웹 서비스입니다.
Streamlit으로 구성된 프론트엔드이며, AI 에이전트 서버(FastAPI)와 HTTP로 통신합니다.

---

## 프로젝트 구조

```
frontend/
└── app/
    ├── 🏠Home.py              # 메인 진입점 — 개인정보 입력 + 선택 정책 대시보드
    ├── api_client.py          # 에이전트 서버 HTTP 클라이언트
    ├── session.py             # 전 페이지 공유 세션 상태 관리
    ├── styles.py              # 공통 CSS (라이트 모드)
    └── pages/
        ├── 1_검색.py          # 맞춤 혜택 검색 (SearchAgent 연결)
        ├── 2_확인.py          # 서류 준비 도우미 (HelperAgent 연결)
        ├── 3_설명.py          # 정책·용어 설명 (GuideAgent 연결)
        └── 🤖도우미.py        # 통합 AI 챗봇 (OrchestratorAgent 연결)
```

---

## 페이지 소개

### 🏠 홈 (Home)
- 이름, 나이, 가구 구성, 소득 수준, 건강 상태, 거주 지역 등 개인정보 입력 및 저장
- 저장된 프로필 요약 카드 표시
- 검색 페이지에서 선택한 정책 목록 관리 (추가 / 제거)

### 🔍 검색 (1_검색)
- 홈에서 입력한 개인정보를 자동으로 참고하여 검색 쿼리 생성
- 카테고리 필터 (생활비·의료·주거·교육·에너지·문화·자립·아동 등 8종) 선택
- SearchAgent(RAG)가 조건에 맞는 복지 혜택을 검색하여 결과 표시
- 내장 정책 목록에서 직접 선택하여 관심 정책 추가 가능

### 📁 확인 (2_확인)
- 검색 페이지에서 선택한 정책 목록 표시
- 정책 선택 시 HelperAgent와 단계별 대화로 서류 준비 체크리스트 안내
- 빠른 응답 버튼(완료 / 건너뛰기 / 전체 보기 / 처음으로)으로 간편하게 진행
- 서류 이미지 업로드 → HelperAgent가 해당 정책 신청에 적합한 서류인지 검증

### 📖 설명 (3_설명)
- 복지 용어, 정책 내용 등 궁금한 점을 자유롭게 질문
- 공문서·안내문 사진 업로드 → GuideAgent가 내용을 쉬운 말로 설명
- 자주 묻는 질문 및 주요 정책 빠른 버튼 제공

### 🤖 도우미 (🤖도우미)
- 검색 / 서류 준비 / 정책 설명 모드 중 선택하여 자유 대화
- 이미지 첨부 기능으로 공문서 사진을 바로 질문에 포함 가능
- OrchestratorAgent가 메시지 내용에 따라 적절한 에이전트로 자동 라우팅

---

## 환경 설정

### 1. 패키지 설치

```bash
pip install streamlit requests
```

### 2. 에이전트 서버 URL 설정

`app/` 폴더 안에 `.streamlit/` 폴더를 만들고 `secrets.toml` 파일을 생성합니다.

```
app/
└── .streamlit/
    └── secrets.toml
```

```toml
# .streamlit/secrets.toml

[api]
base_url = "http://localhost:8000"   # 로컬 개발 시
# base_url = "https://your-agent-server.com"   # 배포된 서버 주소
```

또는 환경변수로도 설정할 수 있습니다.

```bash
export AGENT_BASE_URL="https://your-agent-server.com"
```

> URL 우선순위: `secrets.toml` > 환경변수 > 기본값(`http://localhost:8000`)

---

## 실행 방법

반드시 `app/` 폴더 안에서 실행해야 합니다.

```bash
cd frontend/app
streamlit run 🏠Home.py
```

브라우저에서 `http://localhost:8501` 로 접속합니다.

---

## 사용 흐름

```
1. 🏠 홈      → 개인정보 입력 (나이, 소득 수준, 가구 구성 등)
       ↓
2. 🔍 검색    → 내 조건에 맞는 혜택 검색 → 관심 정책 선택
       ↓
3. 📁 확인    → 선택한 정책의 서류 준비 체크리스트 진행
               + 서류 사진 업로드하여 적합 여부 검증
       ↓
4. 📖 설명    → 모르는 용어나 정책 내용 질문
```

---

## 세션 상태 (페이지 간 공유 데이터)

`session.py`에서 관리하며, 모든 페이지에서 공유됩니다.

| 키 | 타입 | 내용 |
|----|------|------|
| `user_profile` | dict | 개인정보 (나이, 소득, 가구 등) |
| `selected_policies` | list[dict] | 검색에서 선택한 정책 목록 |
| `search_results_raw` | str | 최근 SearchAgent 검색 결과 |

---

## API 연결 구조

`api_client.py` 한 파일에서 모든 에이전트 서버 통신을 담당합니다.

```
페이지          api_client.py 함수       에이전트 서버 엔드포인트
────────────────────────────────────────────────────────────
검색.py    →   api.search()          →   POST /search
확인.py    →   api.helper_chat()     →   POST /helper/chat
확인.py    →   api.helper_verify()   →   POST /helper/verify
설명.py    →   api.guide_text()      →   POST /guide/text
설명.py    →   api.guide_image()     →   POST /guide/image
도우미.py  →   api.chat()            →   POST /chat
```

---

## 주요 기술 스택

| 항목 | 기술 |
|------|------|
| UI 프레임워크 | Streamlit |
| 서버 통신 | requests (HTTP) |
| 상태 관리 | Streamlit session_state |
| 스타일 | 커스텀 CSS (라이트 모드) |
