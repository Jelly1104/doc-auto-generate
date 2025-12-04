"""
전체 직렬 체인 파이프라인 (Full Serial Chain Pipeline)
PRD → IA → Wireframe → Storyboard → SDD → API → TDD

목적: 사용자 입력으로부터 앱 개발에 필요한 모든 문서를 직렬 생성
원칙: 각 문서는 직전 문서를 기반으로 구체화하며, 병렬 생성 금지

사용법:
    python full_pipeline.py --config user_input.yaml --api gemini --stage all
    python full_pipeline.py --config user_input.yaml --api gemini --stage prd  # PRD만
    python full_pipeline.py --config user_input.yaml --api gemini --stage ia   # IA까지
"""

import os
import json
import yaml
import argparse
from datetime import datetime
from typing import Optional, Dict, Any, List, Callable
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

# =============================================================================
# LLM Providers (재사용)
# =============================================================================

class LLMProvider:
    """LLM 제공자 추상 클래스"""
    def generate(self, prompt: str, system: str = "", max_tokens: int = 4096) -> str:
        raise NotImplementedError

class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash"):
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)
        self.genai = genai
    
    def generate(self, prompt: str, system: str = "", max_tokens: int = 4096) -> str:
        full_prompt = f"{system}\n\n{prompt}" if system else prompt
        response = self.model.generate_content(
            full_prompt,
            generation_config=self.genai.types.GenerationConfig(
                max_output_tokens=max_tokens,
                temperature=0.7
            )
        )
        return response.text

class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    def generate(self, prompt: str, system: str = "", max_tokens: int = 4096) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.7
        )
        return response.choices[0].message.content

# =============================================================================
# Pipeline Stage Definitions
# =============================================================================

class PipelineStage(Enum):
    PRD = "prd"
    IA = "ia"
    WIREFRAME = "wireframe"
    STORYBOARD = "storyboard"
    SDD = "sdd"
    API = "api"
    TDD = "tdd"

@dataclass
class StageConfig:
    """각 단계의 설정"""
    name: str
    description: str
    input_stages: List[str]  # 의존하는 이전 단계들
    qa_questions: List[str]  # 자문자답 질문들
    output_template: str
    file_suffix: str

STAGE_CONFIGS: Dict[PipelineStage, StageConfig] = {
    PipelineStage.PRD: StageConfig(
        name="PRD (Product Requirements Document)",
        description="제품 요구사항 정의서 - 문제, 타깃, 기능, 성공지표",
        input_stages=[],
        qa_questions=[
            "이 문제가 실제로 존재하는지 어떻게 검증할 수 있나요?",
            "타깃 사용자가 이 앱을 발견하고 설치하는 경로는?",
            "Must-have 기능 3개만 있어도 앱이 가치를 제공할 수 있나요?",
            "성공 지표가 측정 가능하고 현실적인가요?",
        ],
        output_template="""
# PRD: {app_name}

## 1. 개요
- 한 줄 설명: {one_liner}
- 버전: 1.0
- 작성일: {date}

## 2. 문제 정의
### 2.1 사용자 문제
[문제 상황 기술]

### 2.2 기존 대안의 한계
[경쟁 분석]

## 3. 타깃 사용자
### 3.1 1순위 페르소나
[상세 정보]

### 3.2 사용자 시나리오
[JTBD 형식]

## 4. 핵심 가치 제안
[측정 가능한 가치]

## 5. 기능 요구사항
### 5.1 Must-have (P0)
| ID | 기능명 | 목적 | 성공 조건 |
|----|--------|------|-----------|

### 5.2 Nice-to-have (P1)
| ID | 기능명 | 목적 |
|----|--------|------|

## 6. 성공 지표
| 지표 | 정의 | 목표 |
|------|------|------|

## 7. 제약사항
- 플랫폼: 
- 기술 스택:
- 일정:
- 예산:

## 8. 리스크 및 가설
[검증 필요 항목]
""",
        file_suffix="_PRD.md"
    ),
    
    PipelineStage.IA: StageConfig(
        name="IA (Information Architecture)",
        description="정보 구조 설계 - 메뉴 계층, 네비게이션 구조",
        input_stages=["prd"],
        qa_questions=[
            "사용자가 원하는 기능까지 몇 번의 탭이 필요한가요?",
            "메뉴 구조가 사용자의 멘탈 모델과 일치하나요?",
            "자주 사용하는 기능이 쉽게 접근 가능한가요?",
            "처음 사용자도 길을 잃지 않을 구조인가요?",
        ],
        output_template="""
# IA (Information Architecture): {app_name}

## 1. 메뉴 계층 구조

```
[앱]
├── 홈
│   ├── [주요 기능 1]
│   └── [주요 기능 2]
├── [탭 2]
│   ├── ...
└── 설정
    └── ...
```

## 2. 네비게이션 패턴
- 주 네비게이션: [탭바 / 햄버거 / ...]
- 보조 네비게이션: [백버튼 / 브레드크럼 / ...]

## 3. 화면 목록
| 화면 ID | 화면명 | 뎁스 | 상위 화면 | 진입 조건 |
|---------|--------|------|-----------|-----------|

## 4. 화면 간 관계도
[Mermaid 또는 텍스트 다이어그램]

## 5. 글로벌 요소
- 헤더: [구성 요소]
- 탭바: [구성 요소]
- 모달/바텀시트: [사용 케이스]

## 6. PRD 기능 매핑
| PRD 기능 ID | 화면 ID | 비고 |
|-------------|---------|------|
""",
        file_suffix="_IA.md"
    ),
    
    PipelineStage.WIREFRAME: StageConfig(
        name="Wireframe Requirements",
        description="와이어프레임 요구사항 - 화면별 상세 명세",
        input_stages=["prd", "ia"],
        qa_questions=[
            "이 화면의 핵심 사용자 액션은 무엇인가요?",
            "필수 입력 필드와 선택 입력 필드는?",
            "에러 상태와 빈 상태는 어떻게 표시하나요?",
            "접근성 요구사항(터치 영역, 폰트 크기)은?",
        ],
        output_template="""
# Wireframe Requirements: {app_name}

## 화면별 상세 명세

### S-001: [화면명]

#### 기본 정보
- 화면 ID: S-001
- PRD 기능 ID: F-001
- 진입 경로: [어디서 이 화면으로 오는가]

#### 레이아웃 구조
```
┌─────────────────────────┐
│ [헤더 영역]              │
├─────────────────────────┤
│                         │
│ [컨텐츠 영역]            │
│                         │
├─────────────────────────┤
│ [액션 영역]              │
└─────────────────────────┘
```

#### UI 요소
| 요소 | 타입 | 필수 | 상태 | 액션 |
|------|------|------|------|------|
| [요소명] | Button | Y | Default/Disabled | [액션] |

#### 상태별 화면
- Default: [기본 상태]
- Loading: [로딩 중]
- Empty: [데이터 없음]
- Error: [에러 발생]

#### 인터랙션
- [요소] 탭 → [결과]
- [스와이프] → [결과]

---
[반복...]
""",
        file_suffix="_Wireframe.md"
    ),
    
    PipelineStage.STORYBOARD: StageConfig(
        name="Storyboard Requirements",
        description="스토리보드 요구사항 - 화면 전환 및 애니메이션",
        input_stages=["prd", "ia", "wireframe"],
        qa_questions=[
            "화면 전환 시 어떤 애니메이션이 적절한가요?",
            "사용자 피드백(로딩, 성공, 에러)은 어떻게 표시하나요?",
            "뒤로가기 시 상태는 어떻게 유지되나요?",
            "딥링크로 특정 화면에 직접 진입할 수 있나요?",
        ],
        output_template="""
# Storyboard Requirements: {app_name}

## 1. 메인 플로우

### Flow 1: [플로우명] (예: 첫 사용자 온보딩)

```
[S-001] ──탭──> [S-002] ──완료──> [S-003]
   │                                  │
   └──────건너뛰기──────────────────────┘
```

#### 단계별 상세
| 단계 | 화면 | 트리거 | 전환 효과 | 조건 |
|------|------|--------|-----------|------|
| 1 | S-001 | 앱 실행 | Fade In | 첫 실행 시 |

### Flow 2: [플로우명]
...

## 2. 전환 효과 정의
| 효과명 | 설명 | 사용 케이스 |
|--------|------|-------------|
| Push Right | 오른쪽에서 밀고 들어옴 | 상세 화면 진입 |
| Pop Left | 왼쪽으로 밀려남 | 뒤로가기 |
| Modal Up | 아래에서 올라옴 | 바텀시트, 모달 |

## 3. 사용자 피드백
| 상황 | 피드백 타입 | 지속 시간 |
|------|-------------|-----------|
| 로딩 중 | Skeleton / Spinner | 완료까지 |
| 저장 성공 | Toast | 2초 |
| 에러 | Alert Dialog | 사용자 닫기 |

## 4. 상태 유지 정책
| 화면 | 뒤로가기 시 | 앱 재시작 시 |
|------|-------------|--------------|
""",
        file_suffix="_Storyboard.md"
    ),
    
    PipelineStage.SDD: StageConfig(
        name="SDD (Software Design Document)",
        description="소프트웨어 설계 문서 - 아키텍처, 모듈, 클래스",
        input_stages=["prd", "ia", "wireframe", "storyboard"],
        qa_questions=[
            "어떤 아키텍처 패턴(MVC, MVVM, Clean)이 적합한가요?",
            "모듈 간 의존성은 어떻게 관리하나요?",
            "데이터는 어디에 저장하고 어떻게 동기화하나요?",
            "오프라인 지원이 필요한가요?",
        ],
        output_template="""
# SDD (Software Design Document): {app_name}

## 1. 시스템 아키텍처

### 1.1 아키텍처 패턴
[MVVM / Clean Architecture / ...]

### 1.2 레이어 구조
```
┌─────────────────────────────────┐
│ Presentation Layer (UI/ViewModel)│
├─────────────────────────────────┤
│ Domain Layer (UseCase/Entity)    │
├─────────────────────────────────┤
│ Data Layer (Repository/DataSource)│
└─────────────────────────────────┘
```

## 2. 모듈 구조

### 2.1 모듈 목록
| 모듈명 | 책임 | 의존성 |
|--------|------|--------|

### 2.2 모듈 의존성 다이어그램
```
[App] → [Feature A] → [Core] → [Network]
                   ↘ [Database]
```

## 3. 주요 클래스 설계

### 3.1 [모듈명]

#### 클래스: [ClassName]
```
class ClassName:
    - property1: Type
    - property2: Type
    
    + method1(param: Type) -> ReturnType
    + method2(param: Type) -> ReturnType
```

## 4. 데이터 모델

### 4.1 Entity
| 필드명 | 타입 | 설명 | 제약조건 |
|--------|------|------|----------|

### 4.2 DTO
[서버 통신용 데이터 구조]

## 5. 기술 스택
| 영역 | 기술 | 선정 이유 |
|------|------|-----------|
| 언어 | | |
| 프레임워크 | | |
| 상태관리 | | |
| 네트워크 | | |
| 로컬 DB | | |

## 6. PRD → SDD 매핑
| PRD 기능 ID | 모듈 | 주요 클래스 |
|-------------|------|-------------|
""",
        file_suffix="_SDD.md"
    ),
    
    PipelineStage.API: StageConfig(
        name="API Specification",
        description="API 명세서 - 엔드포인트, 요청/응답, 에러 코드",
        input_stages=["prd", "sdd"],
        qa_questions=[
            "인증 방식은 무엇인가요? (JWT, OAuth, API Key)",
            "에러 응답 형식은 표준화되어 있나요?",
            "페이지네이션 방식은? (offset, cursor)",
            "API 버저닝 전략은?",
        ],
        output_template="""
# API Specification: {app_name}

## 1. 개요

### 1.1 Base URL
- Production: `https://api.example.com/v1`
- Staging: `https://api-staging.example.com/v1`

### 1.2 인증
- 방식: Bearer Token (JWT)
- 헤더: `Authorization: Bearer <token>`

### 1.3 공통 응답 형식
```json
{
  "success": true,
  "data": { ... },
  "error": null
}
```

### 1.4 에러 코드
| 코드 | 메시지 | 설명 |
|------|--------|------|
| 400 | Bad Request | 잘못된 요청 |
| 401 | Unauthorized | 인증 필요 |
| 404 | Not Found | 리소스 없음 |

## 2. 엔드포인트

### 2.1 인증 (Auth)

#### POST /auth/login
- 설명: 로그인
- 인증: 불필요
- Request Body:
```json
{
  "email": "string (required)",
  "password": "string (required)"
}
```
- Response (200):
```json
{
  "accessToken": "string",
  "refreshToken": "string",
  "expiresIn": 3600
}
```
- Errors: 401 (잘못된 인증정보)

---

### 2.2 [도메인명]

#### [METHOD] /[endpoint]
- 설명: 
- 인증: 필요/불필요
- Path Parameters: 
- Query Parameters:
- Request Body:
- Response:
- Errors:

## 3. 데이터 타입 정의

### User
| 필드 | 타입 | 필수 | 설명 |
|------|------|------|------|

## 4. PRD → API 매핑
| PRD 기능 ID | 엔드포인트 |
|-------------|-----------|
""",
        file_suffix="_API.md"
    ),
    
    PipelineStage.TDD: StageConfig(
        name="TDD (Test Design Document)",
        description="테스트 설계 문서 - 테스트 케이스, 시나리오",
        input_stages=["prd", "sdd", "api"],
        qa_questions=[
            "핵심 기능의 성공/실패 기준은 명확한가요?",
            "경계값과 예외 케이스는 정의되어 있나요?",
            "E2E 테스트가 필요한 플로우는?",
            "성능 테스트 기준은?",
        ],
        output_template="""
# TDD (Test Design Document): {app_name}

## 1. 테스트 전략

### 1.1 테스트 피라미드
```
      ┌─────────┐
      │  E2E    │  10%
      ├─────────┤
      │ Integration │  30%
      ├─────────┤
      │   Unit   │  60%
      └─────────┘
```

### 1.2 테스트 도구
| 레벨 | 도구 |
|------|------|
| Unit | [Jest / JUnit / ...] |
| Integration | [Supertest / ...] |
| E2E | [Cypress / Detox / ...] |

## 2. 단위 테스트

### 2.1 [모듈/클래스명]

#### TC-001: [테스트명]
- 대상: `ClassName.methodName()`
- 시나리오: [상황 설명]
- 입력: [입력값]
- 기대 결과: [출력값]
- 검증 포인트: [Assert 내용]

| 케이스 | 입력 | 기대 결과 |
|--------|------|-----------|
| 정상 | ... | ... |
| 빈 값 | ... | Error |
| 경계값 | ... | ... |

## 3. 통합 테스트

### 3.1 API 테스트

#### IT-001: [API 엔드포인트]
- 엔드포인트: `POST /auth/login`
- 선행 조건: [테스트 데이터 준비]
- 입력: [요청 데이터]
- 기대 응답: [응답 코드, 데이터]
- 후처리: [정리 작업]

## 4. E2E 테스트

### 4.1 [플로우명]

#### E2E-001: [시나리오명]
- 플로우: [S-001] → [S-002] → [S-003]
- 사전 조건: [상태]
- 단계:
  1. [액션] → [기대 결과]
  2. [액션] → [기대 결과]
- 성공 조건: [최종 상태]

## 5. 비기능 테스트

### 5.1 성능 테스트
| 항목 | 기준 | 측정 방법 |
|------|------|-----------|
| API 응답 | < 500ms (p95) | k6 |
| 앱 실행 | < 3s | Cold start |

### 5.2 보안 테스트
- [ ] SQL Injection
- [ ] XSS
- [ ] 인증 우회

## 6. PRD → TDD 매핑
| PRD 기능 ID | 테스트 ID | 커버리지 |
|-------------|-----------|----------|
""",
        file_suffix="_TDD.md"
    ),
}

# =============================================================================
# Pipeline Runner
# =============================================================================

@dataclass
class PipelineResult:
    """파이프라인 실행 결과"""
    stage: PipelineStage
    content: str
    qa_log: List[Dict[str, str]]
    token_estimate: int
    timestamp: str

class SerialPipeline:
    """직렬 체인 파이프라인 실행기"""
    
    def __init__(
        self, 
        llm: LLMProvider, 
        output_dir: str = "./output",
        qa_iterations: int = 2
    ):
        self.llm = llm
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.qa_iterations = qa_iterations
        self.results: Dict[PipelineStage, PipelineResult] = {}
        
    def _get_context(self, stage: PipelineStage, user_input: Dict) -> str:
        """이전 단계 결과를 컨텍스트로 구성"""
        config = STAGE_CONFIGS[stage]
        
        context = "## 사용자 입력\n"
        context += yaml.dump(user_input, allow_unicode=True, default_flow_style=False)
        
        for dep_stage_name in config.input_stages:
            dep_stage = PipelineStage(dep_stage_name)
            if dep_stage in self.results:
                context += f"\n\n## {STAGE_CONFIGS[dep_stage].name}\n"
                context += self.results[dep_stage].content
        
        return context
    
    def _run_qa(self, stage: PipelineStage, context: str, content: str) -> tuple[str, List[Dict]]:
        """자문자답 실행"""
        config = STAGE_CONFIGS[stage]
        qa_log = []
        
        for i, question in enumerate(config.qa_questions[:self.qa_iterations]):
            prompt = f"""
당신은 {config.name} 문서 작성 전문가입니다.

## 컨텍스트
{context}

## 현재 문서
{content}

## 검토 질문
{question}

위 질문에 대해 답변하고, 필요하다면 문서를 개선해 주세요.

형식:
[답변]
(질문에 대한 답변)

[개선된 문서]
(개선이 필요한 경우에만 전체 문서 출력, 필요 없으면 "개선 불필요")
"""
            
            response = self.llm.generate(prompt)
            
            # 파싱
            if "[개선된 문서]" in response and "개선 불필요" not in response:
                parts = response.split("[개선된 문서]")
                answer = parts[0].replace("[답변]", "").strip()
                improved = parts[1].strip()
                content = improved
            else:
                answer = response.replace("[답변]", "").strip()
            
            qa_log.append({"question": question, "answer": answer[:500]})
        
        return content, qa_log
    
    def run_stage(self, stage: PipelineStage, user_input: Dict) -> PipelineResult:
        """단일 단계 실행"""
        config = STAGE_CONFIGS[stage]
        print(f"\n{'='*60}")
        print(f"📝 [{config.name}] 생성 시작...")
        print(f"{'='*60}")
        
        # 컨텍스트 구성
        context = self._get_context(stage, user_input)
        
        # 초기 문서 생성
        initial_prompt = f"""
당신은 {config.name} 문서 작성 전문가입니다.

## 컨텍스트
{context}

## 이 문서의 목적
{config.description}

## 출력 형식
{config.output_template}

위 형식에 맞춰 구체적이고 실용적인 문서를 작성해 주세요.
- 이전 단계 문서의 ID(F-001, S-001 등)를 정확히 참조하세요.
- 모호한 표현은 피하고 구체적인 값을 사용하세요.
- 검증이 필요한 부분은 [가설] 또는 [TODO]로 표시하세요.

앱 이름: {user_input.get('app_name', 'App')}
한 줄 설명: {user_input.get('one_liner', '')}
생성일: {datetime.now().strftime('%Y-%m-%d')}
"""
        
        content = self.llm.generate(initial_prompt, max_tokens=8000)
        print(f"  ✅ 초기 문서 생성 완료")
        
        # 자문자답
        print(f"  🔄 QA 검토 중...")
        content, qa_log = self._run_qa(stage, context, content)
        print(f"  ✅ QA 완료 ({len(qa_log)}개 질문)")
        
        # 결과 저장
        result = PipelineResult(
            stage=stage,
            content=content,
            qa_log=qa_log,
            token_estimate=len(content) // 4,
            timestamp=datetime.now().isoformat()
        )
        
        self.results[stage] = result
        
        # 파일 저장
        output_path = self.output_dir / f"{user_input.get('app_name', 'app')}{config.file_suffix}"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  📄 저장: {output_path}")
        
        return result
    
    def run_all(self, user_input: Dict, until_stage: Optional[PipelineStage] = None) -> Dict[PipelineStage, PipelineResult]:
        """전체 파이프라인 실행"""
        
        print("\n" + "="*60)
        print("🚀 직렬 체인 파이프라인 시작")
        print("="*60)
        
        stages_to_run = list(PipelineStage)
        if until_stage:
            stages_to_run = stages_to_run[:stages_to_run.index(until_stage) + 1]
        
        for stage in stages_to_run:
            self.run_stage(stage, user_input)
        
        # 요약 출력
        print("\n" + "="*60)
        print("📊 파이프라인 완료 요약")
        print("="*60)
        
        total_tokens = 0
        for stage, result in self.results.items():
            print(f"  - {STAGE_CONFIGS[stage].name}: ~{result.token_estimate:,} 토큰")
            total_tokens += result.token_estimate
        
        print(f"\n  총 토큰 사용량 추정: ~{total_tokens:,} 토큰")
        print(f"  출력 디렉토리: {self.output_dir}")
        
        return self.results

# =============================================================================
# Main
# =============================================================================

def get_sample_input() -> Dict:
    return {
        "app_name": "FitLunch",
        "one_liner": "직장인을 위한 점심시간 10분 운동 앱",
        "problem": {
            "user_pain": [
                "점심시간이 짧아 운동하기 어려움",
                "헬스장 없이 사무실에서 운동하고 싶음",
                "어떤 운동을 해야 할지 모름"
            ],
            "existing_alternatives_limit": "유튜브는 영상이 길고 검색이 번거로움"
        },
        "target": {
            "primary": {
                "age": "30대",
                "job": "사무직",
                "context": "점심시간 1시간, 사무실 또는 회사 근처"
            },
            "motivation": "짧은 시간에 건강 관리"
        },
        "features": {
            "must_have": [
                "시간 기반 운동 추천",
                "운동 타이머",
                "운동 기록"
            ],
            "nice_to_have": ["소셜 공유", "챌린지"]
        },
        "constraints": {
            "platform": "Android",
            "budget": "2000만원",
            "timeline": "3개월",
            "tech": "Flutter, Firebase"
        }
    }

def main():
    parser = argparse.ArgumentParser(description='전체 직렬 체인 파이프라인')
    parser.add_argument('--config', type=str, help='사용자 입력 YAML 파일')
    parser.add_argument('--api', type=str, choices=['gemini', 'openai'], default='gemini')
    parser.add_argument('--api-key', type=str, help='API 키')
    parser.add_argument('--output', type=str, default='./output', help='출력 디렉토리')
    parser.add_argument('--stage', type=str, default='all', 
                        choices=['all', 'prd', 'ia', 'wireframe', 'storyboard', 'sdd', 'api', 'tdd'],
                        help='실행할 단계 (해당 단계까지 실행)')
    parser.add_argument('--qa-iterations', type=int, default=2, help='QA 반복 횟수')
    parser.add_argument('--sample', action='store_true', help='샘플 데이터로 테스트')
    
    args = parser.parse_args()
    
    # API 키
    api_key = args.api_key or os.environ.get(
        'GEMINI_API_KEY' if args.api == 'gemini' else 'OPENAI_API_KEY'
    )
    
    if not api_key:
        print(f"❌ API 키가 필요합니다.")
        print(f"   환경변수 설정: {'GEMINI_API_KEY' if args.api == 'gemini' else 'OPENAI_API_KEY'}")
        return
    
    # LLM 초기화
    if args.api == 'gemini':
        llm = GeminiProvider(api_key)
    else:
        llm = OpenAIProvider(api_key)
    
    # 입력 데이터
    if args.sample:
        user_input = get_sample_input()
        print("📌 샘플 데이터 사용")
    elif args.config:
        with open(args.config, 'r', encoding='utf-8') as f:
            user_input = yaml.safe_load(f)
    else:
        print("❌ --config 또는 --sample 필요")
        return
    
    # 파이프라인 실행
    pipeline = SerialPipeline(llm, output_dir=args.output, qa_iterations=args.qa_iterations)
    
    until_stage = None if args.stage == 'all' else PipelineStage(args.stage)
    pipeline.run_all(user_input, until_stage=until_stage)


if __name__ == "__main__":
    main()
