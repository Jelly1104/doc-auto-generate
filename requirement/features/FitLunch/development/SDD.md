```markdown
---
status: draft
P25-12-04
P25-12-04
author: AI 자동화 에이전트
source: planning/PRD.md, design/Storyboard_REQ.md
---

# SDD (Software Design Document): FitLunch 앱

---

## 1. 개요

### 1-1. 목적

본 기술 설계 문서는 FitLunch 앱의 기술적인 구조, 데이터 모델, API 설계, 그리고 핵심 비즈니스 로직을 상세히 정의한다. 이를 통해 개발팀은 일관성 있고 효율적인 방식으로 앱을 개발하고 유지보수할 수 있다.

### 1-2. 범위
* **포함:**
    *   FitLunch 앱의 전체 시스템 아키텍처 및 컴포넌트 설계
    *   데이터 모델 정의 및 ERD (Entity Relationship Diagram) 설계
    *   API 엔드포인트 정의 및 인증/인가 방식 설계
    *   핵심 비즈니스 로직 (시간 기반 운동 추천, 운동 기록 저장) 상세 설계
    *   성능 및 보안 요구사항 정의
    *   구현 계획 및 파일 구조 정의
*   **제외:**
    *   UI/UX 디자인 상세 (Storyboard_REQ.md 참조)
    *   Firebase 설정 및 배포 관련 상세 내용
    *   외부 결제 시스템 연동 (1차 MVP에서 제외)

### 1-3. 관련 문서
*   PRD: `planning/PRD.md` (F-001, F-002, F-003 기능 요구사항 정의)
*   Storyboard: `design/Storyboard_REQ.md` (WF-001 ~ WF-006 화면 인터랙션 정의)

## 2. 시스템 아키텍처

### 2-1. 전체 구조

FitLunch 앱은 Flutter 기반의 클라이언트, Firebase를 활용한 백엔드, 그리고 API Gateway로 구성된다.

```mermaid
graph TD
    Client(Flutter App) --> API_Gateway(API Gateway);
    API_Gateway --> Firebase_Functions(Firebase Functions);
    Firebase_Functions --> Firebase_Auth(Firebase Auth);
    Firebase_Functions --> Firestore(Firestore);
    Firebase_Functions --> Firebase_Analytics(Firebase Analytics);
    style Client fill:#f9f,stroke:#333,stroke-width:2px
    style API_Gateway fill:#ccf,stroke:#333,stroke-width:2px
    style Firebase_Functions fill:#ccf,stroke:#333,stroke-width:2px
    style Firestore fill:#fcc,stroke:#333,stroke-width:2px
    style Firebase_Auth fill:#fcc,stroke:#333,stroke-width:2px
    style Firebase_Analytics fill:#fcc,stroke:#333,stroke-width:2px
```

### 2-2. 컴포넌트 구성

**Backend (Firebase Functions):**
*   `RoutineService`: 시간 기반 운동 루틴 추천 로직 (PRD F-001 구현)
*   `HistoryService`: 운동 기록 저장 및 조회 로직 (PRD F-003 구현)

**Frontend (Flutter):**
*   `HomeScreen`: 메인 화면, 운동 루틴 선택 및 시작 (WF-001)
*   `WorkoutScreen`: 운동 진행 화면, 타이머 및 가이드 (WF-002)
*   `HistoryScreen`: 운동 기록 캘린더 뷰 (WF-003)

## 3. 데이터 설계

### 3-1. 데이터 모델

**User**

```
User
├── id: UUID (PK)
├── email: string
├── name: string
├── created_at: datetime
└── updated_at: datetime
```

**WorkoutRoutine**

```
WorkoutRoutine
├── id: UUID (PK)
├── name: string
├── duration: integer (minutes)
├── description: string
├── created_at: datetime
└── updated_at: datetime
```

**Exercise**

```
Exercise
├── id: UUID (PK)
├── name: string
├── description: string
├── video_url: string (애니메이션 URL)
├── duration: integer (seconds)
└── created_at: datetime
└── updated_at: datetime
```

**WorkoutRoutineExercise**

```
WorkoutRoutineExercise
├── id: UUID (PK)
├── workout_routine_id: UUID (FK → WorkoutRoutine)
├── exercise_id: UUID (FK → Exercise)
├── sequence: integer (운동 순서)
└── sets: integer (세트 수)
└── reps: integer (횟수)
```

**WorkoutHistory**

```
WorkoutHistory
├── id: UUID (PK)
├── user_id: UUID (FK → User)
├── workout_routine_id: UUID (FK → WorkoutRoutine)
├── start_time: datetime
├── end_time: datetime
└── created_at: datetime
```

### 3-2. ERD

```mermaid
erDiagram
    User {
        uuid id PK
        string email
        string name
        datetime created_at
        datetime updated_at
    }
    WorkoutRoutine {
        uuid id PK
        string name
        integer duration
        string description
        datetime created_at
        datetime updated_at
    }
    Exercise {
        uuid id PK
        string name
        string description
        string video_url
        integer duration
        datetime created_at
        datetime updated_at
    }
    WorkoutRoutineExercise {
        uuid id PK
        uuid workout_routine_id FK
        uuid exercise_id FK
        integer sequence
        integer sets
        integer reps
    }
    WorkoutHistory {
        uuid id PK
        uuid user_id FK
        uuid workout_routine_id FK
        datetime start_time
        datetime end_time
        datetime created_at
    }
    User ||--o{ WorkoutHistory : "performs"
    WorkoutRoutine ||--o{ WorkoutHistory : "includes"
    WorkoutRoutine ||--o{ WorkoutRoutineExercise : "contains"
    Exercise ||--o{ WorkoutRoutineExercise : "is part of"
```

### 3-3. 인덱스
*   `WorkoutHistory`: `user_id`, `created_at` - 사용자별 운동 기록 조회 성능 향상
*   `WorkoutRoutineExercise`: `workout_routine_id`, `sequence` - 운동 루틴 내 운동 순서 조회 성능 향상

## 4. API 설계

상세 API 명세는 `development/API.md` 참조.

### 4-1. API 목록
*   `POST /api/v1/routines`: 새로운 운동 루틴 생성 (관리자 권한)
*   `GET /api/v1/routines/{id}`: 특정 운동 루틴 조회
*   `GET /api/v1/routines?duration={duration}`: 특정 시간(duration)의 운동 루틴 목록 조회 (PRD F-001)
*   `POST /api/v1/histories`: 운동 기록 생성 (PRD F-003)
*   `GET /api/v1/histories?date={date}`: 특정 날짜의 운동 기록 조회 (PRD F-003)
*   `GET /api/v1/histories/calendar?year={year}&month={month}`: 월별 운동 기록 캘린더 정보 조회 (PRD F-003)

### 4-2. 인증/인가
*   **인증 방식:** Firebase Auth를 통한 JWT 기반 인증
*   **권한 체계:**
    *   일반 사용자: 자신의 운동 기록 조회 및 생성 가능
    *   관리자: 모든 운동 루틴 조회/생성/수정/삭제 가능

## 5. 비즈니스 로직

### 5-1. 시간 기반 운동 추천 (RoutineService.get_routines_by_duration)

**입력:** `duration` (운동 시간, 분 단위)

**처리:**

1.  Firestore에서 `WorkoutRoutine` 컬렉션 조회 (duration 필터링)
2.  조회된 운동 루틴 목록을 클라이언트에 반환

**출력:** `WorkoutRoutine[]` (운동 루틴 목록)

**예외 처리:**
*   해당 시간에 맞는 운동 루틴이 없는 경우: 빈 목록 반환

### 5-2. 운동 기록 저장 (HistoryService.create_history)

**입력:** `user_id`, `workout_routine_id`, `start_time`, `end_time`

1.  입력 데이터 유효성 검사 (user_id, workout_routine_id 존재 여부 확인)
2.  Firestore에 `WorkoutHistory` 문서 생성
3.  생성된 문서 ID를 클라이언트에 반환

**출력:** `WorkoutHistory.id` (생성된 운동 기록 ID)
*   유효하지 않은 `user_id` 또는 `workout_routine_id`인 경우: 400 Bad Request 에러 반환

## 6. 외부 연동

### 6-1. Firebase Auth
*   **목적:** 사용자 인증 및 권한 관리
*   **방식:** Firebase Auth SDK
*   **인증:** 이메일/비밀번호, Google/Apple 소셜 로그인
*   **타임아웃:** 10초
*   **재시도 정책:** 3회 재시도 (간격: 1초)

### 6-2. Firebase Analytics
*   **목적:** 사용자 행동 분석 및 앱 성능 측정
*   **방식:** Firebase Analytics SDK
*   **인증:** Firebase 프로젝트 설정 기반 자동 인증
*   **타임아웃:** 5초
*   **재시도 정책:** 1회 재시도 (간격: 0.5초)

## 7. 성능 요구사항
*   **응답 시간:** API 응답 시간 500ms 이내 (90% 기준)
*   **동시 처리량:** 초당 100건 이상의 API 요청 처리
*   **데이터 용량:** 1년 기준 운동 기록 데이터 100GB 예상

## 8. 보안 고려사항
*   모든 API 요청에 대해 Firebase Auth를 통한 인증/인가 적용
*   사용자 비밀번호는 Firebase Auth에 안전하게 저장
*   민감한 데이터는 Firestore의 보안 규칙을 통해 접근 제한
*   데이터 전송 시 HTTPS 프로토콜 사용

## 9. 구현 계획

### 9-1. 파일 구조

```
src/
├── backend/
│   └── routines/
│       ├── router.py
│       ├── service.py
│       ├── repository.py
│       └── models.py
│   └── histories/
│       ├── router.py
│       ├── service.py
│       ├── repository.py
│       └── models.py
└── web/
    └── home/
        ├── components/
        ├── hooks/
        └── pages/
    └── workout/
        ├── components/
        ├── hooks/
        └── pages/
    └── history/
        ├── components/
        ├── hooks/
        └── pages/
```

### 9-2. 구현 순서

1.  Firebase 프로젝트 설정 및 Firebase Auth 연동
2.  User 모델 및 API 구현 (인증/인가)
3.  WorkoutRoutine, Exercise 모델 및 API 구현 (관리자 기능)
4.  시간 기반 운동 추천 API (RoutineService, PRD F-001) 구현
5.  WorkoutHistory 모델 및 API 구현 (HistoryService, PRD F-003)
6.  Flutter 앱 UI 개발 (HomeScreen, WorkoutScreen, HistoryScreen, WF-001 ~ WF-003)
7.  Firebase Analytics 연동 및 데이터 수집 설정

## 10. 관련 코드
*   `src/backend/routines/router.py`
*   `src/backend/routines/service.py`
*   `src/backend/histories/router.py`
*   `src/backend/histories/service.py`
*   `src/web/home/pages/home_screen.dart`
*   `src/web/workout/pages/workout_screen.dart`
*   `src/web/history/pages/history_screen.dart`
*   `tests/backend/test_routines_service.py`
*   `tests/backend/test_histories_service.py`

## 11. 변경 이력
*   **2025-12-04:** 최초 작성 (AI 자동화 에이전트)
```
