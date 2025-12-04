```markdown
---
status: draft
P25-12-03
P25-12-03
author: ATO Team
source: development/SDD.md
---

# API 명세: doc-auto-generation

---

## 1. 개요

* **Base URL:** `/api/v1/doc-auto-generation`
* **인증:** Bearer Token (JWT)
* **Content-Type:** application/json

## 2. API 목록

* `POST /doc-auto-generation`: 문서 자동 생성 요청
* `GET /doc-auto-generation/{id}`: 생성된 문서 조회
* `GET /doc-auto-generation/download/{id}`: 생성된 문서 다운로드

## 3. API 상세

### 3-1. 문서 자동 생성 요청

**Endpoint:** `POST /api/v1/doc-auto-generation`

**설명:** 기획자가 입력한 기능명, 요약, 배경 정보를 바탕으로 PRD부터 TDD까지 9종 문서를 자동으로 생성하는 기능.

**Request Headers:**
* `Authorization`: Bearer {token}
* `Content-Type`: application/json

**Request Body:**

```json
{
  "title": "string (필수)",
  "summary": "string (필수)",
  "background": "text (필수)"
}
```

**Response 200:**

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "title": "string",
    "summary": "string",
    "background": "text",
    "created_at": "2023-10-03T00:00:00Z"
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
        "field": "title",
        "message": "기능명은 필수 입력 사항입니다."
      },
      {
        "field": "summary",
        "message": "요약은 필수 입력 사항입니다."
      },
      {
        "field": "background",
        "message": "배경은 필수 입력 사항입니다."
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

### 3-2. 생성된 문서 조회

**설명:** 생성된 문서의 상세 정보를 조회하는 기능.

**Request Headers:**
* `Authorization`: Bearer {token}

**Path Parameters:**
* `id`: 리소스 ID (UUID)

### 3-3. 생성된 문서 다운로드

**설명:** 생성된 문서를 ZIP 파일 형식으로 다운로드하는 기능.

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "download_url": "string",
    "message": "문서가 성공적으로 다운로드되었습니다."
  }
}
```

## 4. 에러 코드

* **VALIDATION_ERROR:** 입력값 유효성 검사 실패
* **UNAUTHORIZED:** 인증 실패 또는 토큰 만료
* **NOT_FOUND:** 리소스 없음
* **INTERNAL_ERROR:** 서버 내부 오류

## 5. 변경 이력

* **2023-10-03:** 최초 작성 (ATO Team)
```