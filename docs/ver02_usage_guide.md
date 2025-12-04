# Ver02 사용 가이드

Ver02 문서 자동 생성 시스템 사용 방법

## 목차

- [Ver02란?](#ver02란)
- [Ver01과의 차이점](#ver01과의-차이점)
- [설치 및 설정](#설치-및-설정)
- [CLI 사용법](#cli-사용법)
- [API 사용법](#api-사용법)
- [트러블슈팅](#트러블슈팅)

---

## Ver02란?

Ver02는 기존 Ver01의 개선 버전으로, 다음 기능이 추가되었습니다:

- ✅ **멀티 LLM Provider**: Gemini/OpenAI 선택 가능
- ✅ **YAML 기반 입력**: 구조화된 입력으로 검증 강화
- ✅ **QA 자문자답**: 각 문서 생성 후 품질 자동 검증
- ✅ **단계별 실행 제어**: 특정 단계까지만 실행 가능
- ✅ **비용 최적화 모드**: 4단계 통합 모드 지원

---

## Ver01과의 차이점

| 항목 | Ver01 | Ver02 |
|------|-------|-------|
| 입력 방식 | CLI 인자 6개 | YAML 파일 (구조화) |
| LLM Provider | OpenAI만 | Gemini/OpenAI 선택 |
| 품질 검증 | 플레이스홀더 체크 | QA 자문자답 2~5회 |
| 단계 제어 | 전체만 | 특정 단계까지 가능 |
| 비용 절감 | 없음 | 4단계 통합 모드 |
| 하위 호환성 | - | Ver01 그대로 동작 |

---

## 설치 및 설정

### 1. 패키지 설치

```bash
# 기존 패키지 (Ver01)
pip install openai pydantic

# Ver02 추가 패키지
pip install google-generativeai pyyaml
```

또는 uv 사용:

```bash
uv add google-generativeai pyyaml
```

### 2. 환경변수 설정

`.env` 파일 생성:

```bash
# Gemini 사용 시
GEMINI_API_KEY=your_gemini_api_key

# OpenAI 사용 시 (Ver01과 동일)
OPENAI_API_KEY=your_openai_api_key
OPENAI_API_BASE=https://api.openai.com/v1  # (선택)
```

### 3. API 키 발급

**Gemini (권장 - 비용 50% 절감)**
1. [Google AI Studio](https://makersuite.google.com/app/apikey) 접속
2. API 키 생성
3. `.env`에 `GEMINI_API_KEY` 추가

**OpenAI**
1. [OpenAI Platform](https://platform.openai.com/api-keys) 접속
2. API 키 생성
3. `.env`에 `OPENAI_API_KEY` 추가

---

## CLI 사용법

### 기본 사용

#### 1. YAML 입력 파일 준비

```bash
# 템플릿 복사
cp requirement/templates/USER_INPUT_TEMPLATE.yaml requirement/user_inputs/my_app.yaml

# my_app.yaml 편집
vim requirement/user_inputs/my_app.yaml
```

#### 2. 전체 파이프라인 실행 (9단계)

```bash
python -m scripts.doc_auto_generation.generate_docs_v2 \
  --yaml requirement/user_inputs/my_app.yaml \
  --provider gemini
```

출력:
```
🚀 Ver02 문서 생성 파이프라인 시작
============================================================
   기능명: MyApp
   모드: full
   QA 반복: 2회
   출력: requirement/features/MyApp
============================================================

[1/9] FEATURE_REQUEST (기능 요청서)
------------------------------------------------------------
   📝 초기 문서 생성 중...
   🔍 QA 검증 중 (2회)...
    [QA 1] 개선율: 15.3%
    [QA 2] 개선율: 8.7%
   ✨ 최종 정제 중...
✅ 완료
   - 토큰: ~1,234
   - QA: 2회
   - 출력: requirement/features/MyApp/planning/FEATURE_REQUEST.md

...

============================================================
📊 생성 완료 요약
============================================================
   총 단계: 9
   총 토큰: ~15,432
   출력 디렉토리: requirement/features/MyApp
============================================================
```

### 고급 옵션

#### PRD까지만 생성

```bash
python -m scripts.doc_auto_generation.generate_docs_v2 \
  --yaml requirement/user_inputs/my_app.yaml \
  --provider gemini \
  --until prd
```

#### 비용 절감 모드 (4단계 통합)

```bash
python -m scripts.doc_auto_generation.generate_docs_v2 \
  --yaml requirement/user_inputs/my_app.yaml \
  --provider gemini \
  --mode optimized
```

4단계 모드:
1. PRD 통합 (FEATURE_REQUEST + PRD)
2. IA + Wireframe 통합
3. SDD + API 통합
4. TDD 간소화

**토큰 약 18% 절감**

#### QA 반복 횟수 조정

```bash
# QA 없이 (빠른 생성)
python -m scripts.doc_auto_generation.generate_docs_v2 \
  --yaml requirement/user_inputs/my_app.yaml \
  --qa-iterations 0

# QA 5회 (최고 품질)
python -m scripts.doc_auto_generation.generate_docs_v2 \
  --yaml requirement/user_inputs/my_app.yaml \
  --qa-iterations 5
```

#### OpenAI 사용

```bash
python -m scripts.doc_auto_generation.generate_docs_v2 \
  --yaml requirement/user_inputs/my_app.yaml \
  --provider openai \
  --model gpt-4o-mini
```

#### JSON 리포트 출력

```bash
python -m scripts.doc_auto_generation.generate_docs_v2 \
  --yaml requirement/user_inputs/my_app.yaml \
  --json
```

---

## API 사용법

### FastAPI 서버 실행

```bash
uvicorn src.backend.app:app --reload
```

### Ver02 엔드포인트

#### POST `/api/doc_auto_generation/v2/execute`

**Request Body:**

```json
{
  "user_input": {
    "app_name": "MyApp",
    "one_liner": "앱 설명",
    "problem": {
      "user_pain": ["불편1", "불편2", "불편3"],
      "existing_alternatives_limit": "기존 대안의 한계"
    },
    "target": {
      "primary": {
        "age": "30대",
        "job": "개발자",
        "context": "업무 중",
        "pain_point": "시간 부족"
      },
      "motivation": "효율성 향상"
    },
    "features": {
      "must_have": [
        {"name": "기능1", "description": "설명1", "success_criteria": "조건1"},
        {"name": "기능2", "description": "설명2", "success_criteria": "조건2"},
        {"name": "기능3", "description": "설명3", "success_criteria": "조건3"}
      ]
    },
    "constraints": {
      "platform": "Web",
      "budget": "1000만원",
      "timeline": "2개월"
    }
  },
  "llm_provider": "gemini",
  "pipeline_mode": "full",
  "qa_iterations": 2
}
```

**Response:**

```json
{
  "feature": "MyApp",
  "output_root": "requirement/features/MyApp",
  "pipeline_mode": "full",
  "qa_iterations": 2,
  "files": [
    {
      "stage": "feature_request",
      "name": "FEATURE_REQUEST.md",
      "path": "requirement/features/MyApp/planning/FEATURE_REQUEST.md",
      "tokens": 1234,
      "qa_count": 2
    }
    // ... 나머지 단계
  ],
  "total_tokens": 15432,
  "total_count": 9,
  "timestamp": "2025-12-04T10:30:00"
}
```

### Python에서 직접 호출

```python
from scripts.doc_auto_generation.generate_docs_v2 import generate_documents_v2

# YAML 파일 경로로 호출
report = generate_documents_v2(
    yaml_path="requirement/user_inputs/my_app.yaml",
    llm_provider="gemini",
    pipeline_mode="full",
    qa_iterations=2
)

print(f"생성 완료: {report['total_count']}개 문서")
print(f"총 토큰: {report['total_tokens']:,}")
```

---

## 트러블슈팅

### 1. API 키 에러

```
❌ GEMINI_API_KEY 환경변수가 설정되지 않았습니다.
```

**해결:**
- `.env` 파일에 API 키 추가
- 또는 환경변수 직접 설정: `export GEMINI_API_KEY=your_key`

### 2. 패키지 없음 에러

```
ImportError: google-generativeai 패키지 필요
```

**해결:**
```bash
pip install google-generativeai
```

### 3. 입력 검증 실패

```
❌ 입력 검증 실패:
  - problem.user_pain은 최소 2개 이상이어야 합니다.
```

**해결:**
- YAML 파일의 필수 필드 확인
- `requirement/templates/USER_INPUT_TEMPLATE.yaml` 참고

### 4. QA 시간 너무 오래 걸림

**해결:**
- QA 반복 횟수 줄이기: `--qa-iterations 1`
- 또는 QA 비활성화: `--qa-iterations 0`

### 5. 비용 절감 필요

**해결 1: Gemini 사용**
```bash
--provider gemini  # OpenAI 대비 50% 저렴
```

**해결 2: 4단계 통합 모드**
```bash
--mode optimized  # 토큰 18% 절감
```

**해결 3: QA 최소화**
```bash
--qa-iterations 1  # 또는 0
```

---

## 다음 단계

- [Ver02 아키텍처](./ver02_architecture.md) - 내부 구조 이해
- [Ver01→Ver02 마이그레이션](./ver02_migration_guide.md) - 기존 사용자용

---

**문제가 해결되지 않으면?**
- GitHub Issues: https://github.com/your-repo/issues
- ATO 팀 Slack: #ai-doc-generation
