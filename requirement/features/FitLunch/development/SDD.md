```markdown
---
status: draft
P25-12-04
P25-12-04
author: {작성자}
source: planning/PRD.md, design/Storyboard_REQ.md
---

# SDD (Software Design Document): FitLunch 앱의 10분 운동 가이드 기능

---

## 1. 개요

### 1-1. 목적

이 기술 설계 문서는 FitLunch 앱의 10분 운동 가이드 기능을 구현하기 위한 상세한 기술 설계를 제시한다. 이 기능은 직장인들이 점심시간을 활용하여 쉽게 운동할 수 있도록 돕고, 사용자에게 건강 관리 및 성취감을 제공하는 데 기여한다.

### 1-2. 범위
* **포함:** 10분 운동 가이드 기능의 전체 아키텍처, 데이터 모델, API 명세, 비즈니스 로직 및 보안 요구사항.
* **제외:** 결제 기능 및 비회원 사용자의 데이터 관리.

### 1-3. 관련 문서
* PRD: `planning/PRD.md`
* Storyboard: `design/Storyboard_REQ.md`

## 2. 시스템 아키텍처

### 2-1. 전체 구조

```
[Client]
    ↓
[API Gateway]
    ↓
[FitLunch Service]
    ↓
[Firebase (Auth, Firestore, Analytics)]
```

### 2-2. 컴포넌트 구성

**Backend:**
* `User Service`: 사용자 인증 및 관리 역할.
* `Workout Service`: 운동 가이드 및 기록 관리 역할.
* `Notification Service`: 푸시 알림 관리 역할.

**Frontend:**
* `MainScreen`: 추천 운동 및 운동 기록을 표시하는 컴포넌트.
* `WorkoutTimer`: 운동 타이머 및 가이드를 제공하는 컴포넌트.
* `Challenge`: 친구와 기록 공유 및 배지 지급 기능을 제공하는 컴포넌트.

## 3. 데이터 설계

### 3-1. 데이터 모델

**User**

```
User
├── id: UUID (PK)
├── name: string
├── email: string
├── created_at: datetime
└── updated_at: datetime
```

**WorkoutRecord**

```
WorkoutRecord
├── id: UUID (PK)
├── user_id: UUID (FK → User)
├── workout_type: string
├── duration: integer
├── completed_at: datetime
```

### 3-2. ERD

```
User 1 ──── N WorkoutRecord
```

### 3-3. 인덱스
* `User`: email - 사용자 중복 방지.
* `WorkoutRecord`: user_id, completed_at - 사용자의 운동 기록 조회 최적화.

## 4. API 설계

상세 API 명세는 `development/API.md` 참조.

### 4-1. API 목록
* `POST /api/v1/users`: 사용자 등록
* `GET /api/v1/users/{id}`: 사용자 정보 조회
* `POST /api/v1/workouts`: 운동 기록 추가
* `GET /api/v1/workouts/{user_id}`: 사용자 운동 기록 조회

### 4-2. 인증/인가
* **인증 방식:** JWT
* **권한 체계:** 모든 사용자에게 자신의 운동 기록에 대한 접근 권한 부여.

## 5. 비즈니스 로직

### 5-1. 운동 기록 추가

**입력:** { user_id, workout_type, duration }

**처리:**
1. 사용자의 인증 상태 확인.
2. 운동 기록 데이터 유효성 검사.
3. 운동 기록을 데이터베이스에 저장.

**출력:** 저장된 운동 기록 데이터.

**예외 처리:**
* 인증 실패: 401 Unauthorized.
* 데이터 유효성 검사 실패: 400 Bad Request.

### 5-2. 운동 기록 조회

**입력:** { user_id }

**처리:**
1. 사용자의 인증 상태 확인.
2. 사용자 ID에 해당하는 운동 기록을 조회.

**출력:** 사용자 운동 기록 리스트.

## 6. 외부 연동

### 6-1. Firebase
* **목적:** 사용자 인증 및 데이터 저장.
* **방식:** REST API
* **인증:** Firebase Authentication
* **타임아웃:** 5초
* **재시도 정책:** 최대 3회 재시도.

## 7. 성능 요구사항
* **응답 시간:** API 호출 시 200ms 이하.
* **동시 처리량:** 사용자 1,000명 동시 접속 가능.
* **데이터 용량:** 1,000,000 사용자 기준 500MB 예상.

## 8. 보안 고려사항
* 모든 API 요청은 HTTPS를 통해 전송해야 한다.
* 사용자 데이터는 Firebase의 보안 규칙에 따라 암호화하여 저장한다.
* 민감한 데이터(예: 비밀번호)는 해싱하여 저장한다.

## 9. 구현 계획

### 9-1. 파일 구조

```
src/
├── backend/
│   ├── user/
│   │   ├── router.py
│   │   ├── service.py
│   │   ├── repository.py
│   │   └── models.py
│   └── workout/
│       ├── router.py
│       ├── service.py
│       ├── repository.py
│       └── models.py
└── web/
    └── main/
        ├── components/
        ├── hooks/
        └── pages/
```

### 9-2. 구현 순서

1. 사용자 인증 기능 구현: 사용자 등록 및 로그인.
2. 운동 기록 추가 기능 구현: 운동 데이터를 데이터베이스에 저장.
3. 운동 기록 조회 기능 구현: 사용자의 운동 기록을 조회.

## 10. 관련 코드
* `src/backend/user`
* `src/backend/workout`
* `tests/`
  
---

## 11. 변경 이력
* **2025-12-04:** 최초 작성 ({작성자})
```
