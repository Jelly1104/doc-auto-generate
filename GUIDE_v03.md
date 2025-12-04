# ✨ Doc Generator v0.3 완성 가이드

> 터미널 CLI 기반 백엔드에서 웹 기반 풀스택 애플리케이션으로 업그레이드되었습니다.

## 🎯 v0.3에서 새로워진 점

### ✅ 웹 UI

- **Next.js + React 18**: 모던한 프론트엔드 프레임워크
- **Tailwind CSS + shadcn UI**: 완성도 높은 디자인 시스템
- **반응형 디자인**: 모바일/태블릿/데스크톱 최적화

### ✅ 백엔드 API

- **FastAPI**: 고성능 Python API 프레임워크
- **비동기 처리**: 논블로킹 문서 생성
- **Swagger UI**: 자동 API 문서화

### ✅ 사용자 경험

- **실시간 진행상황**: 2초 폴링으로 실시간 상태 업데이트
- **문서 미리보기**: Markdown 렌더링 지원
- **배치 다운로드**: 생성된 모든 문서를 ZIP으로 다운로드

### ✅ 배포

- **Docker 지원**: `docker-compose up`으로 원클릭 배포
- **프로덕션 준비**: 환경 변수 기반 설정

---

## 📦 설치 및 실행

### 1단계: 기본 설정

```bash
# 프로젝트 루트에서
chmod +x setup.sh
./setup.sh
```

이 스크립트는 다음을 자동으로 처리합니다:

- Python/Node.js 확인
- 백엔드/프론트엔드 의존성 설치
- 환경 파일 가이드

### 2단계: API 키 설정

```bash
# .env 파일 생성
cp .env.example .env

# API 키 추가
# 다음 중 하나를 선택하세요:
# - OPENAI_API_KEY (권장)
# - GEMINI_API_KEY
# - CLAUDE_API_KEY
nano .env
```

### 3단계: 서버 실행

**로컬 개발 (권장):**

```bash
# 터미널 1: 백엔드
python -m uvicorn scripts.doc_auto_generation.server_v03:app --reload

# 터미널 2: 프론트엔드
cd src/web && npm run dev
```

또는 **Docker로 실행:**

```bash
docker-compose up --build
```

### 4단계: 접속

```
http://localhost:3000
```

---

## 💡 사용 예시

### 예시 1: 피트니스 앱 문서 생성

**입력:**

- 프로젝트명: `FitTrack - 개인 피트니스 추적 앱`
- 설명: `사용자의 운동 루틴과 진행상황을 추적하는 모바일 앱`
- 타깃 사용자: `25-40세 직장인, 운동 초보자`
- 주요 기능:
  - 운동 기록 및 추적
  - AI 기반 운동 추천
  - 소셜 챌린지
  - 영양 관리
- 비즈니스 목표: `6개월 내 1만 명 활성 사용자 확보`

**생성되는 문서:**

1. FEATURE_REQUEST.md - 기능 요청서
2. PRD.md - 제품 요구사항 정의
3. IA.md - 정보 구조
4. UserFlow.md - 사용자 플로우
5. WIREFRAME_REQ.md - 와이어프레임 요구사항
6. STORYBOARD_REQ.md - 스토리보드
7. SDD.md - 시스템 설계 문서
8. API.md - API 스펙
9. TDD.md - 테스트 계획

### 예시 2: 전자상거래 플랫폼

**입력:**

- 프로젝트명: `ShopHub - B2B 마켓플레이스`
- 설명: `소상공인 판매자와 도매 구매자를 연결하는 플랫폼`
- 타깃 사용자: `중소 도매 사업가, 소상공인`
- 주요 기능:
  - 상품 카탈로그 및 검색
  - 주문 관리 시스템
  - 결제 및 정산
  - 판매자 대시보드
- 비즈니스 목표: `월 500건 거래액 $100만 달성`

**생성 결과:**

- 완전한 비즈니스 문서 세트
- 개발팀을 위한 명확한 요구사항
- 디자인팀을 위한 IA/UX 가이드
- QA팀을 위한 테스트 계획

---

## 🔍 주요 기능 상세

### 1. 동적 기능 입력

```typescript
// 입력 폼에서 기능을 동적으로 추가/제거
const [key_features, setKeyFeatures] = useState([""]);

// + 기능 추가: 새로운 입력 필드 추가
// - 제거: 해당 필드 삭제
```

### 2. 실시간 진행상황 모니터링

```
상태 흐름:
pending → in_progress → completed
                     ↓
                    failed (에러 발생 시)
```

각 단계의 상태:

- ⏳ 대기: 아직 시작되지 않음
- ⚙️ 진행 중: 생성 중
- ✅ 완료: 성공
- ❌ 실패: 에러 발생

### 3. QA 반복 검증

각 문서 생성 후 자동으로 품질 검증:

- 단계별 QA 질문으로 문서 개선
- 최대 5회까지 반복 가능
- 자동으로 개선된 버전 생성

### 4. 문서 미리보기

생성된 문서를 즉시 볼 수 있습니다:

- Markdown 포매팅 적용
- 이미지/테이블 렌더링
- 링크 클릭 가능

---

## 🚀 고급 설정

### 커스텀 LLM 모델 선택

```python
# api_v03.py에서 지원하는 모델:
llm_provider = "openai"      # GPT-4, GPT-3.5-turbo
llm_provider = "gemini"      # Gemini Pro, Gemini 2.0
llm_provider = "claude"      # Claude 3, Claude 2
```

### 파이프라인 모드

**Full Mode (9단계):**

- 모든 문서 생성
- 가장 상세한 결과
- 약 15-30분 소요

**Compact Mode (4단계):**

- 핵심 문서만 생성 (PRD, IA, UserFlow, SDD)
- 빠른 결과
- 약 5-10분 소요

### 환경 변수 커스터마이징

```bash
# 프로덕션 배포
ENV=production
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=WARNING

# CORS 설정
ALLOWED_ORIGINS=https://mydomain.com,https://api.mydomain.com

# 기본 경로 변경 (선택)
TEMPLATE_ROOT=/custom/templates
OUTPUT_ROOT=/custom/output
```

---

## 📁 생성되는 파일 구조

```
requirement/features/{project_name}/
├── planning/
│   ├── FEATURE_REQUEST.md      # 기능 요청서
│   ├── PRD.md                  # 제품 요구사항
│   ├── IA.md                   # 정보 구조
│   ├── UserFlow.md             # 사용자 플로우
│   └── Wireframe_Requirements.md
├── design/
│   ├── STORYBOARD_Requirements.md
│   └── Wireframe_Specifications.md
├── development/
│   ├── SDD.md                  # 시스템 설계
│   ├── API_Specification.md    # API 스펙
│   └── TDD.md                  # 테스트 계획
└── metadata.json               # 생성 메타데이터
```

---

## 🔧 트러블슈팅

### "LLM 연결 실패" 오류

```bash
# .env 파일 확인
cat .env | grep API_KEY

# API 키 형식 확인 (예: OpenAI)
# OPENAI_API_KEY=sk-...

# 없으면 추가
echo "OPENAI_API_KEY=sk-..." >> .env
```

### "문서 생성 중 오류" 오류

```bash
# 1. 백엔드 로그 확인
docker-compose logs api

# 2. API 상태 확인
curl http://localhost:8000/health

# 3. 백엔드 재시작
docker-compose restart api
```

### 프론트엔드 에러

```bash
# 1. 캐시 삭제
cd src/web && rm -rf .next node_modules

# 2. 재설치
npm install

# 3. 개발 서버 재시작
npm run dev
```

---

## 📊 성능 최적화

### API 응답 시간 개선

- **비동기 처리**: 여러 요청 동시 처리
- **폴링 간격**: 진행상황 조회는 2초마다
- **배치 다운로드**: ZIP 압축으로 네트워크 최적화

### 프론트엔드 성능

- **정적 생성**: Next.js export로 정적 사이트
- **Lazy Loading**: 큰 문서는 필요시만 로딩
- **CSS 최적화**: Tailwind의 내장 압축 활용

---

## 🌐 배포 가이드

### Vercel 배포 (프론트엔드만)

```bash
# src/web만 Vercel에 배포
cd src/web
vercel
```

### AWS EC2 배포

```bash
# Docker 설치
sudo apt-get install docker.io docker-compose

# 소스 코드 클론
git clone <repository>
cd 25.49W_testBuilder

# 서버 시작
docker-compose up -d

# 상태 확인
docker-compose logs -f
```

### 자체 서버 배포

```bash
# 1. Python/Node 설치
sudo apt-get install python3.11 nodejs

# 2. 프로젝트 설정
./setup.sh

# 3. Systemd 서비스 등록
sudo cp docker-compose.yml /etc/systemd/system/
sudo systemctl start doc-generator
```

---

## 📝 다음 단계

1. ✅ **로컬에서 테스트**: `http://localhost:3000`
2. 📖 **문서 생성 테스트**: 샘플 프로젝트로 테스트
3. 🔑 **API 키 설정**: 각 LLM 프로바이더 키 등록
4. 🚀 **프로덕션 배포**: Docker나 클라우드로 배포

---

## 💬 피드백

버그나 제안사항이 있으시면:

- GitHub Issues 열기
- 로그 공유: `docker-compose logs > logs.txt`

---

**Doc Generator v0.3 - 이제 웹에서 시작하세요! 🎉**
