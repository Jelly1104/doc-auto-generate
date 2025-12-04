```markdown
---
status: draft
P25-12-04
P25-12-04
author: AI 자동화 에이전트
source: development/SDD.md
---

# API 명세: FitLunch 앱

---

## 1. 개요

본 API 명세는 FitLunch 앱의 백엔드 API 엔드포인트, 요청/응답 스키마, 에러 코드를 상세히 정의한다. SDD에 정의된 기술 설계를 기반으로 API 인터페이스를 구체화한다.
* **Base URL:** `/api/v1`
* **인증:** Bearer Token (JWT), SDD 4-2 참조
* **Content-Type:** application/json

## 2. API 목록
* `POST /routines`: 운동 루틴 생성 (관리자 권한 필요)
* `GET /routines`: 운동 루틴 목록 조회 (PRD F-001)
* `GET /routines/{id}`: 특정 운동 루틴 조회
* `PUT /routines/{id}`: 운동 루틴 수정 (관리자 권한 필요)
* `DELETE /routines/{id}`: 운동 루틴 삭제 (관리자 권한 필요)
* `POST /histories`: 운동 기록 생성 (PRD F-003)
* `GET /histories`: 운동 기록 목록 조회 (사용자 본인 기록만)
* `GET /histories/{id}`: 특정 운동 기록 조회 (사용자 본인 기록만)
* `PUT /histories/{id}`: 운동 기록 수정 (사용자 본인 기록만)
* `DELETE /histories/{id}`: 운동 기록 삭제 (사용자 본인 기록만)

## 3. API 상세

### 3-1. 운동 루틴 생성 (관리자)

**Endpoint:** `POST /api/v1/routines`

**설명:** 새로운 운동 루틴을 생성한다. 관리자 권한이 필요하다. SDD 5-1 참조

**Request Headers:**
* `Authorization`: Bearer {token}
* `Content-Type`: application/json

**Request Body:**

```json
{
  "name": "string (필수)",
  "description": "string (선택)",
  "duration": "integer (필수, 분 단위)",
  "exercises": "array (필수, exercise ID 목록)",
  "tags": "array (선택, 태그 목록, 예: '사무실', '초급')"
}
```

**Response 201:**

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "name": "string",
    "description": "string",
    "duration": "integer",
    "exercises": ["uuid"],
    "tags": ["string"],
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "입력값 유효성 검사 실패",
    "details": [
      {
        "field": "name",
        "message": "이 필드는 필수입니다."
      },
      {
        "field": "duration",
        "message": "0보다 큰 정수여야 합니다."
      }
    ]
  }
}
```

```json
{
  "success": false,
  "error": {
    "code": "UNAUTHORIZED",
    "message": "인증이 필요합니다."
  }
}
```

### 3-2. 운동 루틴 목록 조회

**설명:** 운동 루틴 목록을 조회한다. PRD F-001을 구현한다.

**Request Headers:**
* `Authorization`: Bearer {token}

**Query Parameters:**
* `page`: 페이지 번호 (기본값: 1)
* `limit`: 페이지당 항목 수 (기본값: 20, 최대: 100)
* `sort`: 정렬 기준 (예: created_at:desc, duration:asc)
* `tag`: 태그 필터 (예: tag=사무실)
* `duration_min`: 최소 운동 시간 (분)
* `duration_max`: 최대 운동 시간 (분)

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "name": "string",
        "description": "string",
        "duration": "integer",
        "exercises": ["uuid"],
        "tags": ["string"]
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 20,
      "total": 100,
      "total_pages": 5
    }
  }
}
```

**설명:** 특정 ID의 운동 루틴을 조회한다.

**Path Parameters:**
* `id`: 루틴 ID (UUID)

```json
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "운동 루틴을 찾을 수 없습니다."
  }
}
```

**설명:** 기존 운동 루틴 정보를 수정한다. 관리자 권한이 필요하다.

**Endpoint:** `DELETE /api/v1/routines/{id}`

**설명:** 특정 ID의 운동 루틴을 삭제한다. 관리자 권한이 필요하다.

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "deleted": true
  }
}
```

### 3-6. 운동 기록 생성

**설명:** 사용자의 운동 기록을 생성한다. PRD F-003을 구현한다.

```json
{
  "routine_id": "uuid (필수, 운동 루틴 ID)",
  "start_time": "datetime (필수, ISO 8601 형식, 예: 2024-01-01T12:00:00Z)",
  "end_time": "datetime (필수, ISO 8601 형식)",
  "calories_burned": "number (선택, 소모 칼로리)"
}
```

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "user_id": "uuid",
    "routine_id": "uuid",
    "start_time": "2024-01-01T12:00:00Z",
    "end_time": "2024-01-01T12:10:00Z",
    "calories_burned": 100,
    "created_at": "2024-01-01T12:10:00Z"
  }
}
```

**Endpoint:** `GET /api/v1/histories`

**설명:** 사용자의 운동 기록 목록을 조회한다. 사용자 본인의 기록만 조회 가능하다.

**Query Parameters:**
* `page`: 페이지 번호 (기본값: 1)
* `limit`: 페이지당 항목 수 (기본값: 20, 최대: 100)
* `sort`: 정렬 기준 (예: start_time:desc, calories_burned:asc)
* `start_date`: 시작 날짜 (2025-12-04 형식)
* `end_date`: 종료 날짜 (2025-12-04 형식)

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "user_id": "uuid",
        "routine_id": "uuid",
        "start_time": "2024-01-01T12:00:00Z",
        "end_time": "2024-01-01T12:10:00Z",
        "calories_burned": 100
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 20,
      "total": 50,
      "total_pages": 3
    }
  }
}
```

### 3-8. 운동 기록 단건 조회

### 3-9. 운동 기록 수정

**설명:** 기존 운동 기록 정보를 수정한다. 사용자 본인의 기록만 수정 가능하다.

```json
{
  "routine_id": "uuid (선택, 운동 루틴 ID)",
  "start_time": "datetime (선택, ISO 8601 형식)",
  "end_time": "datetime (선택, ISO 8601 형식)",
  "calories_burned": "number (선택, 소모 칼로리)"
}
```

### 3-10. 운동 기록 삭제

**설명:** 특정 ID의 운동 기록을 삭제한다. 사용자 본인의 기록만 삭제 가능하다.

## 4. 에러 코드
* **VALIDATION_ERROR:** 입력값 유효성 검사 실패 (400)
* **UNAUTHORIZED:** 인증 실패 또는 토큰 만료 (401)
* **FORBIDDEN:** 권한 없음 (403)
* **NOT_FOUND:** 리소스 없음 (404)
* **CONFLICT:** 중복 데이터 (409)
* **INTERNAL_ERROR:** 서버 내부 오류 (500)

## 5. 변경 이력
* **2025-12-04:** 최초 작성 (AI 자동화 에이전트)
```
