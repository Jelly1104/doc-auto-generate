# 🚀 Doc Generator v0.3 - 빠른 시작 가이드

자동 마크다운 문서 생성 플랫폼의 웹 버전입니다.

## 📋 목차

1. [설치](#설치)
2. [로컬 개발](#로컬-개발)
3. [웹 사용법](#웹-사용법)
4. [Docker 배포](#docker-배포)
5. [API 문서](#api-문서)
6. [문제 해결](#문제-해결)

---

## 🔧 설치

### 요구사항

- Python 3.9+
- Node.js 18+
- npm 또는 yarn

### 자동 설정 (권장)

```bash
# 프로젝트 루트에서
chmod +x setup.sh
./setup.sh
```

### 수동 설정

#### 백엔드 설정

```bash
# 의존성 설치
pip install -e .

# 환경 변수 설정
# .env 파일 생성 후 API 키 추가
echo "OPENAI_API_KEY=sk-..." >> .env
```

#### 프론트엔드 설정

```bash
cd src/web

# 의존성 설치
npm install

# 환경 변수 설정 (선택)
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" >> .env.local
```

---

## 🏃 로컬 개발

### 방법 1: 개별 터미널에서 실행

**터미널 1 - 백엔드 실행:**

```bash
python -m uvicorn scripts.doc_auto_generation.server_v03:app --reload
```

- 주소: http://localhost:8000
- API 문서: http://localhost:8000/docs (Swagger UI)

**터미널 2 - 프론트엔드 실행:**

```bash
cd src/web
npm run dev
```

- 주소: http://localhost:3000

### 방법 2: Docker Compose로 실행

```bash
docker-compose up --build
```

그 후 http://localhost:3000 방문

---

## 💻 웹 사용법

### 1단계: 프로젝트 정보 입력

![폼 화면]

**필수 항목:**

- **프로젝트명**: 프로젝트의 이름 (예: "피트니스 앱")
- **프로젝트 설명**: 전체 개요 및 목표
- **타깃 사용자**: 주 사용층 (예: "25-40세 직장인")
- **비즈니스 목표**: 성과 지표 (예: "월 1000명 신규 사용자")

**선택 항목:**

- **주요 기능**: 구현할 기능들 (동적으로 추가 가능)
- **제약사항**: 기술/비용/시간 제약
- **추가 사항**: 기타 참고 정보

### 2단계: 생성 설정

```
LLM 제공자: OpenAI / Gemini / Claude
파이프라인: Full (9단계) / Compact (4단계)
QA 반복: 0-5회
```

### 3단계: 문서 생성 시작

"문서 생성 시작" 버튼 클릭

### 4단계: 진행상황 모니터링

- 실시간 진행 상태 표시
- 각 단계별 상태 확인
- 완료 후 문서 미리보기

### 5단계: 문서 다운로드

생성 완료 후 "모든 문서 다운로드" 버튼으로 ZIP 파일 다운로드

---

## 🐳 Docker 배포

### 프로덕션 빌드

```bash
# 이미지 빌드
docker-compose build

# 서비스 시작
docker-compose up -d

# 로그 확인
docker-compose logs -f

# 서비스 중지
docker-compose down
```

### 커스텀 설정

`docker-compose.yml` 수정:

```yaml
services:
  api:
    environment:
      - API_PORT=8000
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    ports:
      - "8000:8000"
```

---

## 📚 API 문서

### FastAPI Swagger UI

```
http://localhost:8000/docs
```

### 주요 엔드포인트

#### 1. 건강 상태 확인

```bash
GET /health

# 응답
{
  "status": "ok",
  "version": "0.3.0"
}
```

#### 2. 파이프라인 정보

```bash
GET /pipelines

# 응답
{
  "pipelines": {
    "full": [...],
    "compact": [...]
  }
}
```

#### 3. 문서 생성 시작

```bash
POST /generate

# 요청
{
  "user_input": {
    "project_name": "My App",
    "description": "...",
    "target_users": "...",
    "key_features": ["Feature 1", "Feature 2"],
    "business_goals": "..."
  },
  "config": {
    "llm_provider": "openai",
    "pipeline_mode": "full",
    "qa_iterations": 2
  }
}

# 응답
{
  "request_id": "uuid",
  "status": "pending"
}
```

#### 4. 생성 상태 조회

```bash
GET /generate/{request_id}/status

# 응답
{
  "request_id": "uuid",
  "status": "in_progress",
  "stages": [...]
}
```

#### 5. 생성된 문서 조회

```bash
GET /generate/{request_id}/output

# 응답
{
  "request_id": "uuid",
  "feature_name": "My App",
  "documents": {
    "planning/FEATURE_REQUEST.md": "...",
    "planning/PRD.md": "..."
  }
}
```

#### 6. 생성 작업 취소

```bash
DELETE /generate/{request_id}
```

---

## 🆘 문제 해결

### 1. "API 연결 실패" 오류

**증상:** 프론트엔드에서 API 요청이 실패함

**해결방법:**

```bash
# 백엔드 실행 확인
curl http://localhost:8000/health

# 응답이 없으면 백엔드 시작:
python -m uvicorn scripts.doc_auto_generation.server_v03:app --reload
```

### 2. "API 키 없음" 오류

**증상:** LLM API 키가 없다는 오류

**해결방법:**

```bash
# .env 파일에 API 키 설정
echo "OPENAI_API_KEY=sk-..." >> .env

# 또는 특정 제공자 선택
# - OpenAI: OPENAI_API_KEY
# - Gemini: GEMINI_API_KEY
# - Claude: CLAUDE_API_KEY
```

### 3. Node 모듈 오류

**증상:** "Cannot find module" 오류

**해결방법:**

```bash
cd src/web
rm -rf node_modules package-lock.json
npm install
```

### 4. 포트 충돌

**증상:** "Address already in use" 오류

**해결방법:**

```bash
# 다른 포트로 실행
python -m uvicorn scripts.doc_auto_generation.server_v03:app --port 8001

# 또는 프로세스 종료
lsof -i :8000
kill -9 <PID>
```

### 5. CORS 오류

**증상:** 크로스 도메인 요청 오류

**해결방법:**

- Next.js API 라우터가 프록시 역할을 하므로 보통 발생하지 않음
- Docker에서는 `docker-compose.yml`에서 포트 설정 확인

---

## 📁 디렉토리 구조

```
.
├── scripts/
│   └── doc_auto_generation/
│       ├── api_v03.py           # FastAPI 엔드포인트
│       ├── server_v03.py        # FastAPI 서버
│       ├── generate_docs_v2.py  # 문서 생성 로직
│       ├── llm_providers.py     # LLM 프로바이더
│       ├── qa_engine.py         # QA 검증 엔진
│       └── stage_configs.py     # 파이프라인 설정
│
├── src/web/                     # Next.js 프론트엔드
│   ├── src/
│   │   ├── pages/
│   │   │   ├── index.tsx        # 메인 페이지
│   │   │   ├── progress/        # 진행상황 페이지
│   │   │   ├── _app.tsx
│   │   │   ├── _document.tsx
│   │   │   └── api/             # API 라우터
│   │   ├── components/
│   │   │   └── ui/              # shadcn 컴포넌트
│   │   ├── lib/
│   │   │   ├── api.ts           # API 클라이언트
│   │   │   └── utils.ts
│   │   └── styles/              # Tailwind CSS
│   ├── package.json
│   ├── next.config.ts
│   └── Dockerfile
│
├── requirement/
│   ├── templates/               # 문서 템플릿
│   └── features/                # 생성된 문서 저장
│
├── docker-compose.yml
├── Dockerfile.api
├── setup.sh
├── dev.sh
└── pyproject.toml
```

---

## 🌟 주요 기능

### ✅ 완료된 기능

- [x] FastAPI 백엔드 API
- [x] Next.js + React 프론트엔드
- [x] Tailwind CSS + shadcn UI
- [x] 실시간 진행상황 모니터링
- [x] 멀티 LLM 제공자 지원
- [x] 파이프라인 모드 선택
- [x] 문서 미리보기 및 다운로드
- [x] Docker 배포

### 🚀 향후 개선 사항

- [ ] WebSocket 실시간 업데이트
- [ ] 사용자 인증 및 계정
- [ ] 생성 히스토리 저장
- [ ] 문서 커스터마이징
- [ ] 다국어 지원
- [ ] 다크 모드
- [ ] 생성된 문서 편집 기능
- [ ] 팀 협업 기능

---

## 📞 지원

문제가 발생하면:

1. 로그 확인: `docker-compose logs`
2. API 상태 확인: `curl http://localhost:8000/health`
3. 브라우저 콘솔 확인 (F12)

---

## 📝 라이선스

MIT License
