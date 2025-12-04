"""
PRD 직렬 체인 생성 시스템 (Serial Chain PRD Generator)

목적: 최소 사용자 입력으로부터 완성도 높은 PRD를 직렬 생성
방식: LLM이 각 단계에서 스스로 질문하고 답하며 문서 완성

사용법:
    python prd_serial_chain.py --config user_input.yaml --api gemini
    
필요 패키지:
    pip install openai google-generativeai pyyaml rich
"""

import os
import json
import yaml
import argparse
from datetime import datetime
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod

# Rich for better console output
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.markdown import Markdown
    from rich.progress import Progress, SpinnerColumn, TextColumn
    console = Console()
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    console = None

# =============================================================================
# LLM Provider Abstraction
# =============================================================================

class LLMProvider(ABC):
    """LLM 제공자 추상 클래스"""
    
    @abstractmethod
    def generate(self, prompt: str, system: str = "", max_tokens: int = 4096) -> str:
        pass

class GeminiProvider(LLMProvider):
    """Google Gemini API Provider"""
    
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash"):
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model)
            self.genai = genai
        except ImportError:
            raise ImportError("google-generativeai 패키지를 설치하세요: pip install google-generativeai")
    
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
    """OpenAI GPT API Provider (GPT-4o-mini 등)"""
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key)
            self.model = model
        except ImportError:
            raise ImportError("openai 패키지를 설치하세요: pip install openai")
    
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
# PRD Generation Stages
# =============================================================================

@dataclass
class StageResult:
    """각 단계의 결과물"""
    stage_name: str
    content: str
    questions_asked: List[str]
    answers_given: List[str]
    iteration_count: int
    token_estimate: int

class PRDStage:
    """PRD 생성의 각 단계를 정의"""
    
    STAGES = [
        {
            "id": "problem_definition",
            "name": "문제 정의",
            "description": "해결하려는 문제와 타깃 사용자 구체화",
            "questions": [
                "사용자가 현재 이 문제를 어떻게 해결하고 있나요? 그 방법의 구체적인 불편함은?",
                "이 문제가 해결되지 않으면 사용자에게 어떤 손해가 발생하나요?",
                "타깃 사용자의 하루 일과 중 이 앱을 사용할 구체적인 순간은 언제인가요?",
            ],
            "output_format": """
## 1. 문제 정의

### 1.1 문제 상황
[구체적인 문제 상황 기술]

### 1.2 타깃 사용자 페르소나
- **1순위 페르소나**: [상세 정보]
- **2순위 페르소나**: [상세 정보]

### 1.3 사용자 시나리오 (Job-to-be-Done)
1. [트리거] → [행동] → [기대 결과]
2. ...

### 1.4 검증이 필요한 가설
- [ ] [가설 1]
- [ ] [가설 2]
"""
        },
        {
            "id": "value_proposition",
            "name": "가치 제안",
            "description": "핵심 가치와 성공 지표 정의",
            "questions": [
                "이 앱이 제공하는 가치를 사용자 관점에서 측정 가능하게 표현하면?",
                "경쟁 서비스 대비 이 앱만의 차별점은 무엇인가요?",
                "이 앱이 성공했다고 판단할 수 있는 구체적인 수치 기준은?",
            ],
            "output_format": """
## 2. 가치 제안

### 2.1 핵심 가치 (Value Proposition)
- **사용자 관점**: [측정 가능한 가치]
- **비즈니스 관점**: [수익/성장 관점 가치]

### 2.2 경쟁 우위
| 비교 항목 | 경쟁사 A | 경쟁사 B | 우리 앱 |
|-----------|----------|----------|---------|
| ... | ... | ... | ... |

### 2.3 성공 지표 (KPIs)
| 지표명 | 정의 | 측정 방법 | 목표값 |
|--------|------|-----------|--------|
| ... | ... | ... | ... |
"""
        },
        {
            "id": "feature_requirements",
            "name": "기능 요구사항",
            "description": "Must-have/Nice-to-have 기능 정의 및 유저 스토리",
            "questions": [
                "각 기능이 없으면 앱을 출시할 수 없나요? (Must-have 검증)",
                "이 기능의 성공 조건은 무엇인가요? 어떻게 '잘 작동한다'고 판단하나요?",
                "기능 간 의존성이 있나요? 어떤 순서로 개발해야 하나요?",
            ],
            "output_format": """
## 3. 기능 요구사항

### 3.1 기능 목록

#### Must-have (P0)
| ID | 기능명 | 목적 | 사용자 플로우 | 성공 조건 |
|----|--------|------|---------------|-----------|
| F-001 | ... | ... | ... | ... |

#### Nice-to-have (P1)
| ID | 기능명 | 목적 | 우선순위 근거 |
|----|--------|------|---------------|
| F-101 | ... | ... | ... |

### 3.2 유저 스토리 (Must-have만)
- **F-001**: As a [역할], I want [행동], so that [가치]
  - Acceptance Criteria:
    - [ ] ...

### 3.3 기능 의존성 다이어그램
```
F-001 (로그인) → F-002 (홈) → F-003 (핵심 기능)
```
"""
        },
        {
            "id": "screen_flow",
            "name": "화면 및 플로우",
            "description": "화면 목록과 사용자 플로우 정의",
            "questions": [
                "신규 사용자가 첫 방문부터 핵심 가치를 경험하기까지 몇 단계가 필요한가요?",
                "각 화면에서 사용자가 반드시 해야 하는 행동은 무엇인가요?",
                "에러 상황이나 예외 케이스는 어떻게 처리하나요?",
            ],
            "output_format": """
## 4. 화면 및 플로우

### 4.1 화면 목록
| 화면 ID | 화면명 | 목적 | 주요 요소 | 연결 화면 |
|---------|--------|------|-----------|-----------|
| S-001 | ... | ... | ... | ... |

### 4.2 메인 플로우 (Happy Path)
```
앱 실행 → [S-001] 스플래시 → [S-002] 온보딩 → [S-003] 홈 → ...
```

### 4.3 예외 플로우
- **로그인 실패**: [S-002] → 에러 모달 → 재시도
- **네트워크 오류**: 전역 에러 핸들링 → 재시도 버튼

### 4.4 화면별 상세
#### S-001: [화면명]
- **진입 조건**: ...
- **UI 요소**: 버튼, 입력 필드, 리스트 등
- **사용자 액션**: ...
- **이탈 조건**: ...
"""
        },
        {
            "id": "non_functional",
            "name": "비기능 요구사항",
            "description": "성능, 보안, 접근성 등 비기능 요구사항",
            "questions": [
                "앱의 응답 속도 기준은? (예: 화면 전환 0.3초 이내)",
                "민감 정보를 다루나요? 어떤 보안 조치가 필요한가요?",
                "접근성 기준은? (시각/청각 장애 사용자 고려)",
            ],
            "output_format": """
## 5. 비기능 요구사항

### 5.1 성능
| 항목 | 기준 | 측정 방법 |
|------|------|-----------|
| 앱 실행 시간 | 3초 이내 | Cold start 측정 |
| API 응답 | 500ms 이내 | p95 기준 |

### 5.2 보안
- [ ] 인증 방식: [OAuth2.0 / JWT 등]
- [ ] 민감 정보 암호화: [대상 데이터]
- [ ] 개인정보 처리방침 필요 여부

### 5.3 접근성
- [ ] 최소 글자 크기: 14pt
- [ ] 색상 대비: WCAG 2.1 AA 기준

### 5.4 기술 제약
- 플랫폼: [Android/iOS/Web]
- 최소 지원 버전: [Android 8.0 / iOS 13]
- 외부 연동: [Firebase, 결제 API 등]
"""
        },
        {
            "id": "risks_validation",
            "name": "리스크 및 검증",
            "description": "주요 리스크와 가설 검증 계획",
            "questions": [
                "이 프로젝트가 실패할 수 있는 가장 큰 이유는?",
                "개발 전에 반드시 검증해야 할 가설은?",
                "기술적으로 가장 어려울 것으로 예상되는 부분은?",
            ],
            "output_format": """
## 6. 리스크 및 검증

### 6.1 리스크 매트릭스
| 카테고리 | 리스크 | 영향도 | 발생 확률 | 대응 방안 |
|----------|--------|--------|-----------|-----------|
| 제품 | ... | 높음 | 중간 | ... |
| 기술 | ... | ... | ... | ... |
| 비즈니스 | ... | ... | ... | ... |

### 6.2 가설 검증 계획
| 가설 | 검증 방법 | 성공 기준 | 일정 |
|------|-----------|-----------|------|
| [사용자가 X를 원한다] | 설문조사 | 긍정 응답 70% | 1주 |

### 6.3 MVP 범위
- **포함**: F-001, F-002, F-003
- **제외**: F-101, F-102 (검증 후 추가)
"""
        }
    ]

# =============================================================================
# Serial Chain Generator
# =============================================================================

class SerialChainGenerator:
    """직렬 체인 방식의 PRD 생성기"""
    
    def __init__(self, llm: LLMProvider, max_iterations: int = 3):
        self.llm = llm
        self.max_iterations = max_iterations
        self.results: List[StageResult] = []
        
    def _print(self, message: str, style: str = ""):
        """콘솔 출력 (Rich 사용 가능 시 스타일 적용)"""
        if RICH_AVAILABLE and console:
            console.print(message, style=style)
        else:
            print(message)
    
    def _print_panel(self, content: str, title: str):
        """패널 형태로 출력"""
        if RICH_AVAILABLE and console:
            console.print(Panel(content, title=title))
        else:
            print(f"\n=== {title} ===\n{content}\n")
    
    def _build_context(self, user_input: Dict, previous_results: List[StageResult]) -> str:
        """이전 단계 결과를 컨텍스트로 구성"""
        context = "## 사용자 입력 정보\n"
        context += yaml.dump(user_input, allow_unicode=True, default_flow_style=False)
        
        if previous_results:
            context += "\n\n## 이전 단계 결과\n"
            for result in previous_results:
                context += f"\n### {result.stage_name}\n"
                context += result.content
                context += "\n"
        
        return context
    
    def _run_qa_iteration(
        self, 
        stage: Dict, 
        context: str, 
        current_content: str,
        iteration: int
    ) -> tuple[str, List[str], List[str]]:
        """자문자답 반복 실행"""
        
        questions_asked = []
        answers_given = []
        
        # 질문 생성
        question_prompt = f"""
당신은 PRD 작성 전문가입니다. 현재 '{stage['name']}' 단계를 작성 중입니다.

{context}

현재까지 작성된 내용:
{current_content if current_content else "(아직 작성되지 않음)"}

다음 질문 목록 중에서, 현재 내용의 완성도를 높이기 위해 가장 중요한 질문 1개를 선택하고,
해당 질문에 대해 주어진 컨텍스트를 바탕으로 구체적으로 답변해 주세요.

질문 목록:
{chr(10).join(f'- {q}' for q in stage['questions'])}

반드시 아래 형식으로 응답하세요:
[선택한 질문]
(질문 내용)

[답변]
(구체적인 답변 - 가능한 한 구체적인 예시와 수치를 포함)

[개선된 내용]
(이 답변을 반영하여 개선된 문서 내용)
"""
        
        response = self.llm.generate(question_prompt, system="PRD 작성 전문가로서 구체적이고 실용적인 답변을 제공합니다.")
        
        # 응답 파싱 (간단한 파싱)
        if "[선택한 질문]" in response and "[답변]" in response:
            parts = response.split("[답변]")
            question_part = parts[0].replace("[선택한 질문]", "").strip()
            
            if "[개선된 내용]" in parts[1]:
                answer_parts = parts[1].split("[개선된 내용]")
                answer = answer_parts[0].strip()
                improved_content = answer_parts[1].strip()
            else:
                answer = parts[1].strip()
                improved_content = current_content
            
            questions_asked.append(question_part)
            answers_given.append(answer)
            
            return improved_content, questions_asked, answers_given
        
        return response, questions_asked, answers_given
    
    def _generate_stage_content(
        self, 
        stage: Dict, 
        context: str
    ) -> StageResult:
        """단일 단계의 콘텐츠 생성"""
        
        self._print(f"\n📝 [{stage['name']}] 단계 시작...", style="bold blue")
        
        # 초기 콘텐츠 생성
        initial_prompt = f"""
당신은 PRD 작성 전문가입니다. '{stage['name']}' 단계를 작성해 주세요.

## 컨텍스트
{context}

## 이 단계의 목적
{stage['description']}

## 출력 형식
{stage['output_format']}

위 형식에 맞춰 구체적이고 실용적인 내용을 작성해 주세요.
- 모호한 표현(혁신적, 강력한 등)은 피하고 측정 가능한 표현을 사용하세요.
- 가능한 한 구체적인 예시와 수치를 포함하세요.
- 검증이 필요한 부분은 [가설] 태그로 표시하세요.
"""
        
        current_content = self.llm.generate(initial_prompt)
        all_questions = []
        all_answers = []
        
        # 자문자답 반복
        for i in range(self.max_iterations):
            self._print(f"  🔄 반복 {i+1}/{self.max_iterations}...", style="dim")
            
            improved_content, questions, answers = self._run_qa_iteration(
                stage, context, current_content, i
            )
            
            all_questions.extend(questions)
            all_answers.extend(answers)
            
            # 내용이 충분히 개선되었는지 확인
            if improved_content and len(improved_content) > len(current_content) * 0.9:
                current_content = improved_content
        
        # 최종 정제
        final_prompt = f"""
아래 내용을 최종 검토하고 정제해 주세요:

{current_content}

검토 사항:
1. 누락된 정보가 있으면 [TODO: 필요한 정보] 형태로 표시
2. 모호한 표현은 구체화
3. 형식이 일관되도록 정리
4. 중복 제거

정제된 최종 버전만 출력하세요.
"""
        
        final_content = self.llm.generate(final_prompt)
        
        # 토큰 추정 (대략적)
        token_estimate = len(final_content) // 4
        
        return StageResult(
            stage_name=stage['name'],
            content=final_content,
            questions_asked=all_questions,
            answers_given=all_answers,
            iteration_count=self.max_iterations,
            token_estimate=token_estimate
        )
    
    def generate(self, user_input: Dict) -> str:
        """전체 PRD 생성"""
        
        self._print("\n🚀 PRD 직렬 체인 생성 시작\n", style="bold green")
        self._print_panel(
            yaml.dump(user_input, allow_unicode=True, default_flow_style=False),
            "📋 사용자 입력"
        )
        
        for stage in PRDStage.STAGES:
            context = self._build_context(user_input, self.results)
            result = self._generate_stage_content(stage, context)
            self.results.append(result)
            
            self._print(f"  ✅ [{stage['name']}] 완료 (약 {result.token_estimate} 토큰)", style="green")
        
        # 최종 PRD 통합
        final_prd = self._compile_final_prd(user_input)
        
        return final_prd
    
    def _compile_final_prd(self, user_input: Dict) -> str:
        """최종 PRD 문서 컴파일"""
        
        header = f"""# PRD: {user_input.get('app_name', '앱 이름')}

**생성일**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**버전**: 1.0 (AI 생성 초안)
**상태**: 검토 필요

---

## 개요

**한 줄 설명**: {user_input.get('one_liner', '')}

**플랫폼**: {user_input.get('constraints', {}).get('platform', 'TBD')}
**목표 일정**: {user_input.get('constraints', {}).get('timeline', 'TBD')}
**예산**: {user_input.get('constraints', {}).get('budget', 'TBD')}

---

"""
        
        body = "\n\n---\n\n".join([result.content for result in self.results])
        
        footer = """

---

## 부록: 생성 과정 요약

### 질문-답변 로그
"""
        
        for result in self.results:
            footer += f"\n#### {result.stage_name}\n"
            for q, a in zip(result.questions_asked, result.answers_given):
                footer += f"- **Q**: {q[:100]}...\n"
                footer += f"  - **A**: {a[:200]}...\n"
        
        total_tokens = sum(r.token_estimate for r in self.results)
        footer += f"\n### 토큰 사용량 추정\n- 총 약 {total_tokens:,} 토큰\n"
        
        return header + body + footer


# =============================================================================
# Main Entry Point
# =============================================================================

def load_user_input(file_path: str) -> Dict:
    """사용자 입력 파일 로드"""
    with open(file_path, 'r', encoding='utf-8') as f:
        if file_path.endswith('.yaml') or file_path.endswith('.yml'):
            return yaml.safe_load(f)
        elif file_path.endswith('.json'):
            return json.load(f)
        else:
            raise ValueError("지원하지 않는 파일 형식입니다. (.yaml, .yml, .json)")

def get_sample_input() -> Dict:
    """샘플 입력 데이터"""
    return {
        "app_name": "헬스케어 플러스",
        "one_liner": "직장인을 위한 점심시간 운동 루틴 추천 앱",
        "problem": {
            "user_pain": [
                "점심시간에 운동하고 싶지만 뭘 해야 할지 모름",
                "헬스장 가기엔 시간이 부족함",
                "집에서 혼자 운동하면 자세가 맞는지 모름"
            ],
            "existing_alternatives_limit": "유튜브는 영상이 길고, 매번 검색해야 함"
        },
        "target": {
            "primary": {
                "age": "30대",
                "job": "사무직",
                "context": "점심시간 1시간, 회사 근처에서 운동",
                "digital_skill": "중급"
            },
            "motivation": "짧은 시간에 효과적으로 운동하고 건강 관리"
        },
        "features": {
            "must_have": [
                "시간/장소 기반 운동 추천",
                "운동 타이머 및 가이드",
                "운동 기록 저장"
            ],
            "nice_to_have": [
                "친구와 기록 공유",
                "주간 챌린지"
            ]
        },
        "constraints": {
            "platform": "Android 우선",
            "budget": "2000만원",
            "timeline": "3개월",
            "tech": "Firebase, Flutter"
        },
        "business": {
            "revenue_model": "프리미엄 구독 (월 9,900원)",
            "success_metrics": ["DAU 10,000", "주간 운동 완료율 60%"]
        }
    }

def main():
    parser = argparse.ArgumentParser(description='PRD 직렬 체인 생성기')
    parser.add_argument('--config', type=str, help='사용자 입력 YAML/JSON 파일 경로')
    parser.add_argument('--api', type=str, choices=['gemini', 'openai'], default='gemini',
                        help='사용할 LLM API (기본값: gemini)')
    parser.add_argument('--api-key', type=str, help='API 키 (환경변수로도 설정 가능)')
    parser.add_argument('--output', type=str, default='output_prd.md', help='출력 파일 경로')
    parser.add_argument('--iterations', type=int, default=2, help='각 단계 반복 횟수 (기본값: 2)')
    parser.add_argument('--sample', action='store_true', help='샘플 데이터로 테스트')
    
    args = parser.parse_args()
    
    # API 키 설정
    api_key = args.api_key or os.environ.get(
        'GEMINI_API_KEY' if args.api == 'gemini' else 'OPENAI_API_KEY'
    )
    
    if not api_key:
        print(f"❌ API 키가 필요합니다. --api-key 옵션 또는 환경변수를 설정하세요.")
        print(f"   환경변수: {'GEMINI_API_KEY' if args.api == 'gemini' else 'OPENAI_API_KEY'}")
        return
    
    # LLM Provider 초기화
    if args.api == 'gemini':
        llm = GeminiProvider(api_key)
    else:
        llm = OpenAIProvider(api_key)
    
    # 사용자 입력 로드
    if args.sample:
        user_input = get_sample_input()
        print("📌 샘플 데이터를 사용합니다.")
    elif args.config:
        user_input = load_user_input(args.config)
    else:
        print("❌ --config 또는 --sample 옵션이 필요합니다.")
        return
    
    # PRD 생성
    generator = SerialChainGenerator(llm, max_iterations=args.iterations)
    prd = generator.generate(user_input)
    
    # 출력
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(prd)
    
    print(f"\n✅ PRD 생성 완료: {args.output}")
    print(f"📊 총 단계: {len(generator.results)}")
    print(f"📊 총 토큰 추정: {sum(r.token_estimate for r in generator.results):,}")


if __name__ == "__main__":
    main()
