# Doc Generator Web v0.3

Next.js + FastAPI 기반 자동 문서 생성 웹 애플리케이션

## 기술 스택

- **Frontend**: Next.js 14, React 18, TypeScript
- **Styling**: Tailwind CSS + shadcn UI
- **API Client**: Axios
- **Backend**: FastAPI (Python)

## 디렉토리 구조

```
src/web/
├── public/              # 정적 파일
├── src/
│   ├── components/      # React 컴포넌트
│   │   └── ui/          # shadcn UI 컴포넌트
│   ├── lib/
│   │   ├── api.ts       # API 클라이언트
│   │   └── utils.ts     # 유틸리티 함수
│   ├── pages/           # Next.js 페이지
│   │   ├── index.tsx    # 메인 페이지 (폼)
│   │   ├── progress/    # 진행상황 페이지
│   │   ├── _app.tsx     # App 래퍼
│   │   └── _document.tsx # HTML 문서
│   └── styles/          # 전역 스타일
├── next.config.ts       # Next.js 설정
├── tailwind.config.ts   # Tailwind 설정
├── postcss.config.js    # PostCSS 설정
├── tsconfig.json        # TypeScript 설정
└── package.json         # 의존성
```

## 설치 및 실행

### 환경 설정

```bash
# 워크스페이스 루트에서
cd src/web

# 의존성 설치
npm install
```

### 개발 모드

```bash
npm run dev
```

http://localhost:3000 에서 실행됩니다.

### 프로덕션 빌드

```bash
npm run build
npm start
```

## 주요 기능

### 1. 메인 페이지 (`/`)

사용자 입력 폼:

- 프로젝트명, 설명, 타깃 사용자 입력
- 주요 기능 동적 추가
- 비즈니스 목표 입력
- LLM 제공자 선택 (OpenAI, Gemini, Claude)
- 파이프라인 모드 선택 (Full, Compact)
- QA 반복 횟수 설정

### 2. 진행상황 페이지 (`/progress/[requestId]`)

생성 과정 모니터링:

- 실시간 진행 상태 업데이트 (2초 폴링)
- 단계별 상태 표시 (대기, 진행 중, 완료, 실패)
- 예상 토큰 사용량 표시
- 생성된 문서 미리보기 (Markdown 렌더링)
- 문서 다운로드 기능

## API 연동

백엔드 FastAPI 서버와의 통신:

```typescript
// API 클라이언트 초기화
const api = new DocGeneratorAPI("http://localhost:8000");

// 문서 생성 시작
const result = await api.generateDocuments(request);

// 상태 조회
const status = await api.getGenerationStatus(requestId);

// 생성된 문서 조회
const output = await api.getGenerationOutput(requestId);
```

## UI 컴포넌트

shadcn 스타일의 커스텀 컴포넌트:

- `Button`: 다양한 variant와 크기 지원
- `Input`: 기본 입력 필드
- `Textarea`: 멀티라인 입력 필드

## 환경 변수

`.env.local` 파일 생성 (옵션):

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 빌드 및 배포

### Docker를 사용한 배포

```dockerfile
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

EXPOSE 3000

CMD ["npm", "start"]
```

## 주의사항

- Next.js는 정적 export 모드로 설정되어 있습니다 (output: "export")
- API 서버와 CORS 설정을 통해 연동됩니다
- 실시간 상태 업데이트는 폴링 방식을 사용합니다

## 향후 개선 사항

- [ ] WebSocket을 통한 실시간 업데이트
- [ ] 사용자 인증 및 프로젝트 저장
- [ ] 생성 히스토리 조회
- [ ] 문서 커스터마이징 기능
- [ ] 다국어 지원
- [ ] 다크 모드 지원
