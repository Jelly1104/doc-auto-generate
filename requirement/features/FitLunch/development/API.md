```markdown
---
status: draft
P25-12-04
P25-12-04
author: {작성자}
source: development/SDD.md
---

# API 명세: FitLunch 앱의 운동 기록 기능

---

## 1. 개요
* **Base URL:** `/api/v1/workout`
* **인증:** Bearer Token (JWT)
* **Content-Type:** application/json

## 2. API 목록
* `POST /workout`: 운동 기록 생성
* `GET /workout`: 운동 기록 목록 조회
* `GET /workout/{id}`: 특정 운동 기록 조회
* `PUT /workout/{id}`: 운동 기록 수정
* `DELETE /workout/{id}`: 운동 기록 삭제

## 3. API 상세

### 3-1. 운동 기록 생성

**Endpoint:** `POST /api/v1/workout`

**설명:** 사용자가 완료한 운동 기록을 생성한다.

**Request Headers:**
* `Authorization`: Bearer {token}
* `Content-Type`: application/json

**Request Body:**

```json
{
  "exercise_type": "string (필수)",  // 운동 종류 (예: "스쿼트")
  "duration": "integer (필수)",       // 운동 소요 시간 (분)
  "date": "string (필수)"             // 운동 날짜 (ISO 8601 형식)
}
```

**Response 200:**

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "exercise_type": "스쿼트",
    "duration": 10,
    "date": "2025-12-04T00:00:00Z",
    "created_at": "2025-12-04T00:00:00Z"
  }
}
```

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "입력값이 유효하지 않습니다.",
    "details": [
      {
        "field": "exercise_type",
        "message": "운동 종류는 필수입니다."
      },
      {
        "field": "duration",
        "message": "운동 소요 시간은 필수입니다."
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

### 3-2. 운동 기록 목록 조회

**설명:** 사용자의 모든 운동 기록을 조회한다.

**Request Headers:**
* `Authorization`: Bearer {token}

**Query Parameters:**
* `page`: 페이지 번호 (기본값: 1)
* `limit`: 페이지당 항목 수 (기본값: 20, 최대: 100)
* `sort`: 정렬 기준 (예: created_at:desc)

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "exercise_type": "스쿼트",
        "duration": 10,
        "date": "2025-12-04T00:00:00Z"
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

**설명:** 특정 운동 기록의 상세 정보를 조회한다.

**Path Parameters:**
* `id`: 운동 기록 ID (UUID)

```json
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "운동 기록을 찾을 수 없습니다."
  }
}
```

### 3-4. 운동 기록 수정

**설명:** 특정 운동 기록을 수정한다.

```json
{
  "exercise_type": "string (선택)",  // 수정할 운동 종류
  "duration": "integer (선택)"        // 수정할 운동 소요 시간
}
```

### 3-5. 운동 기록 삭제

**Endpoint:** `DELETE /api/v1/workout/{id}`

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "deleted": true
  }
}
```

## 4. 에러 코드
* **VALIDATION_ERROR:** 입력값 유효성 검사 실패
* **UNAUTHORIZED:** 인증 실패 또는 토큰 만료
* **FORBIDDEN:** 권한 없음
* **NOT_FOUND:** 리소스 없음
* **CONFLICT:** 중복 데이터
* **INTERNAL_ERROR:** 서버 내부 오류

## 5. 사용자 인증 기능

### 5-1. 사용자 등록

**Endpoint:** `POST /api/v1/auth/register`

**설명:** 사용자를 등록한다.

```json
{
  "username": "string (필수)",
  "password": "string (필수)"
}
```

```json
{
  "success": true,
  "message": "사용자가 성공적으로 등록되었습니다."
}
```

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "입력값이 유효하지 않습니다."
  }
}
```

### 5-2. 사용자 로그인

**설명:** 사용자가 로그인하여 토큰을 발급받는다.

```json
{
  "success": true,
  "token": "string (JWT 토큰)"
}
```

## 6. 변경 이력
* **2025-12-04:** 최초 작성 ({작성자})
```
