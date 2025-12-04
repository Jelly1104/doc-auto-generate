```markdown
---
status: draft
P25-12-03
P25-12-03
author: ATO Team
source: planning/PRD.md, design/Storyboard_REQ.md
---

# SDD (Software Design Document): doc-auto-generation

---

## 1. 개요

### 1-1. 목적

이 기술 설계 문서의 목적은 기획자가 입력한 정보를 기반으로 PRD부터 TDD까지 총 9종의 문서를 자동으로 생성하는 기능의 설계를 명확히 하고, 구현에 필요한 세부 사항을 정의하는 것이다.

### 1-2. 범위

* **포함:** PRD, SDD, TDD 등 9종 문서의 자동 생성 기능 및 관련 API 설계
* **제외:** 문서 내용의 수동 수정 및 외부 시스템과의 통합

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
[doc-auto-generation Service]
    ↓
[Database]
```

### 2-2. 컴포넌트 구성

**Backend:**
* `DocumentService`: 문서 생성 및 관리 기능을 제공
* `ValidationService`: 문서 간 참조 일관성 검증 기능을 제공

**Frontend:**
* `DocumentForm`: 문서 생성 폼 컴포넌트
* `ValidationResult`: 문서 검증 결과 화면 컴포넌트
* `DownloadLink`: 문서 다운로드 화면 컴포넌트

## 3. 데이터 설계

### 3-1. 데이터 모델

**Document**

```
Document
├── id: UUID (PK)
├── title: string
├── summary: string
├── background: text
├── created_at: datetime
└── updated_at: datetime
```

**GeneratedDocument**

```
GeneratedDocument
├── id: UUID (PK)
├── document_id: UUID (FK → Document)
├── type: string
├── content: text
└── created_at: datetime
```

### 3-2. ERD

```mermaid
erDiagram
    Document {
        uuid id PK
        string title
        string summary
        text background
        datetime created_at
        datetime updated_at
    }
    GeneratedDocument {
        uuid id PK
        uuid document_id FK
        string type
        text content
        datetime created_at
    }
    Document ||--o{ GeneratedDocument : "generates"
```

### 3-3. 인덱스

* `Document`: title - 문서 제목으로 검색 최적화
* `GeneratedDocument`: document_id - 문서 참조 최적화

## 4. API 설계

상세 API 명세는 `development/API.md` 참조.

### 4-1. API 목록

* `POST /api/v1/doc-auto-generation`: 문서 자동 생성 요청
* `GET /api/v1/doc-auto-generation/{id}`: 생성된 문서 조회
* `GET /api/v1/doc-auto-generation/download/{id}`: 생성된 문서 다운로드

### 4-2. 인증/인가

* **인증 방식:** JWT
* **권한 체계:** 사용자 역할에 따라 문서 생성 및 다운로드 권한 부여

## 5. 비즈니스 로직

### 5-1. 문서 자동 생성

**입력:** 기능명, 요약, 배경

**처리:**
1. 사용자가 입력한 정보를 기반으로 Document 엔티티 생성
2. DocumentService에서 9종 문서를 자동으로 생성
3. 각 문서의 내용을 GeneratedDocument 엔티티에 저장

**출력:** 생성된 문서 목록

**예외 처리:**
* 입력값 검증 실패: 에러 메시지 반환
* 문서 생성 중 오류 발생: 에러 메시지 반환

### 5-2. 문서 검증

**입력:** Document ID

**처리:**
1. PRD에서 생성된 ID를 검증
2. SDD와 TDD에서 해당 ID가 함수로 매핑되었는지 확인
3. 검증 결과를 반환

**출력:** 검증 결과 (성공/실패)

**예외 처리:**
* 참조 불일치: 에러 메시지 반환

## 6. 외부 연동

### 6-1. 문서 저장소

* **목적:** 생성된 문서를 안전하게 저장
* **방식:** REST API
* **인증:** JWT
* **타임아웃:** 30초
* **재시도 정책:** 3회 재시도, 2초 간격

## 7. 성능 요구사항

* **응답 시간:** 문서 생성 요청 후 5초 이내
* **동시 처리량:** 10회 요청 동시 처리 가능
* **데이터 용량:** 생성된 문서의 평균 크기 1MB 이하

## 8. 보안 고려사항

* 사용자 입력 데이터는 안전하게 저장되어야 하며, 외부로 유출되지 않아야 한다.
* 모든 API 요청은 인증을 요구하며, 권한이 없는 사용자는 접근할 수 없다.
* 민감 데이터는 암호화하여 저장한다.

## 9. 구현 계획

### 9-1. 파일 구조

```
src/
├── backend/
│   └── doc-auto-generation/
│       ├── router.py
│       ├── service.py
│       ├── repository.py
│       └── models.py
└── web/
    └── doc-auto-generation/
        ├── components/
        ├── hooks/
        └── pages/
```

### 9-2. 구현 순서

1. DocumentService 구현: 문서 생성 로직 작성
2. ValidationService 구현: 문서 검증 로직 작성
3. API 엔드포인트 구현: REST API 작성
4. 프론트엔드 컴포넌트 구현: 문서 생성 폼 및 결과 화면 작성

## 10. 관련 코드

* `src/backend/doc-auto-generation/router.py`
* `src/backend/doc-auto-generation/service.py`
* `src/web/doc-auto-generation/components/DocumentForm.tsx`
* `tests/doc-auto-generation/test_service.py`

## 11. 변경 이력

* **2023-10-03:** 최초 작성 (ATO Team)
```