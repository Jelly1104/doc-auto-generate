"""
Document auto-generation utility with LLM-driven serial chain.
"""
from __future__ import annotations
import argparse
import json
import os
import re
from dataclasses import dataclass, field
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path
from typing import Dict, List, Tuple

from dotenv import load_dotenv

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - optional dependency
    OpenAI = None

load_dotenv()
DEFAULT_DEDUP_THRESHOLD = 0.82
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
AI_CONTEXT_PATHS = [
    Path("/Users/m2-mini/Desktop/eunah/templates/AI_CONTEXT.md"),
    Path("AI_CONTEXT.md"),
]
AI_PLAYBOOK_PATHS = [
    Path("/Users/m2-mini/Desktop/eunah/templates/AI_Playbook.md"),
    Path("AI_Playbook.md"),
]


@dataclass
class GenerationInput:
    feature_name: str
    summary: str
    background: str
    target_user: str
    scenarios: str
    success_criteria: str
    author: str = "AI Agent"
    template_root: Path = field(default_factory=lambda: Path("requirement/templates"))
    output_root: Path = field(default_factory=lambda: Path("requirement/features"))
    dedup_threshold: float = DEFAULT_DEDUP_THRESHOLD


@dataclass
class ChainContext:
    """문서 체인 컨텍스트 - 이전 문서 누적"""
    input_config: GenerationInput
    generated_docs: Dict[str, str]

    def get_prior_docs_text(self) -> str:
        parts: List[str] = []
        for doc_type, content in self.generated_docs.items():
            parts.append(f"# {doc_type}\n\n{content}")
        return "\n\n---\n\n".join(parts)


DOC_CHAIN: List[Tuple[str, str]] = [
    ("planning/FEATURE_REQUEST.md", "FEATURE_REQUEST.md"),
    ("planning/PRD.md", "PRD_TEMPLATE.md"),
    ("planning/IA.md", "IA_TEMPLATE.md"),
    ("planning/UserFlow.md", "USERFLOW_TEMPLATE.md"),
    ("design/Wireframe_REQ.md", "WIREFRAME_REQ_TEMPLATE.md"),
    ("design/Storyboard_REQ.md", "STORYBOARD_REQ_TEMPLATE.md"),
    ("development/SDD.md", "SDD_TEMPLATE.md"),
    ("development/API.md", "API_TEMPLATE.md"),
    ("qa/TDD.md", "TDD_TEMPLATE.md"),
]


DOC_INSTRUCTIONS: Dict[str, str] = {
    "FEATURE_REQUEST": """
사용자 입력을 구조화된 기능 요청서로 변환하라.
비즈니스 목표 수준으로 "왜 필요한가"를 명확히 하라.
""",
    "PRD": """
FEATURE_REQUEST를 기반으로 PRD를 작성하라.

필수 요소:
- 기능 요구사항에 F-001, F-002 등 고유 ID 부여
- 각 F-xxx에 명확한 수용 기준(Acceptance Criteria) 정의
- 성공 기준을 정량적으로 명시 (이후 TDD에서 테스트 케이스로 변환됨)

금지:
- FEATURE_REQUEST 문장을 그대로 복붙하지 말 것
- "최소 입력으로 9종 문서를 자동화하여..." 같은 반복 금지
""",
    "IA": """
PRD를 기반으로 정보 구조(IA)를 작성하라.

필수 요소:
- PRD의 F-xxx를 참조하여 메뉴/화면 구조 설계
- 실제 URL 경로 명시 (예: /doc-generation/request, /doc-generation/result)
- 각 메뉴가 어떤 F-xxx를 구현하는지 매핑

금지:
- PRD 배경/목적을 다시 서술하지 말 것 ("PRD 섹션 1 참조"로 대체)
""",
    "USERFLOW": """
PRD의 사용자 시나리오를 상세 플로우로 변환하라.

필수 요소:
- Mermaid flowchart로 시각화
- 분기 조건 (if/else) 명시
- 예외/에러 흐름 포함
- 각 플로우가 PRD의 어떤 시나리오를 구현하는지 명시

Mermaid 예시:
```mermaid
flowchart TD
    A[시작: 문서 생성 요청] --> B{입력값 검증}
    B -->|성공| C[LLM 호출]
    B -->|실패| D[에러 메시지 표시]
    C --> E{생성 성공?}
    E -->|성공| F[결과 화면]
    E -->|실패| G[재시도 안내]
```
""",
    "WIREFRAME_REQ": """
IA와 UserFlow를 기반으로 화면별 요구사항을 작성하라.
- 각 화면이 어떤 F-xxx/UF-xxx를 구현하는지 매핑
- 필수 UI 요소, 상태(빈/로딩/에러) 명시
- 반복 문구 대신 구체적 요소 이름 사용
""",
    "STORYBOARD_REQ": """
Wireframe을 기반으로 인터랙션/상태 변화를 상세화하라.
- 상태 변화(기본/로딩/성공/에러) 정의
- 전환 애니메이션과 조건 명시
- 각 인터랙션이 어떤 기능 요구사항을 지원하는지 적시
""",
    "SDD": """
PRD + Storyboard를 기반으로 기술 설계서(SDD)를 작성하라.

필수 요소:
- PRD의 각 F-xxx가 어떤 모듈/클래스/함수로 구현되는지 매핑 테이블
- 실제 함수 시그니처 (입력 타입, 출력 타입, 예외)
- Mermaid erDiagram으로 데이터 모델 (컬럼명, 타입, 관계)
- Mermaid sequenceDiagram으로 API 호출 흐름
""",
    "API": """
SDD를 기반으로 API 명세서를 작성하라.

필수 요소:
- SDD의 각 함수가 어떤 엔드포인트로 노출되는지 매핑
- Request Body: 필드명, 타입, 필수 여부, 제약조건, 예시값
- Response Body: 성공/실패 케이스별 스키마
- 에러 코드와 메시지
""",
    "TDD": """
PRD 성공 기준 + API 스펙을 기반으로 테스트 설계서(TDD)를 작성하라.

필수 요소:
- PRD의 각 성공 기준이 어떤 테스트 케이스로 검증되는지 매핑
- 각 테스트 케이스에 구체적 입력값, 예상 출력, 검증 포인트 명시
- pytest 코드로 즉시 변환 가능한 수준의 구체성
""",
}


def deduplicate_text(text: str, threshold: float = DEFAULT_DEDUP_THRESHOLD) -> Tuple[str, int]:
    paras = [p.strip() for p in text.split("\n\n")]
    seen: List[str] = []
    dups = 0
    for para in paras:
        if not para:
            continue
        if any(SequenceMatcher(None, para, prev).ratio() >= threshold for prev in seen):
            dups += 1
            continue
        seen.append(para)
    return "\n\n".join(seen) + ("\n" if text.endswith("\n") else ""), dups


def load_text_from_candidates(paths: List[Path]) -> str:
    for path in paths:
        if path.exists():
            try:
                return path.read_text(encoding="utf-8")
            except Exception:
                continue
    return ""


def get_llm_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None
    base = os.getenv("OPENAI_API_BASE")
    try:
        return OpenAI(api_key=api_key, base_url=base) if base else OpenAI(api_key=api_key)
    except Exception:
        return None


def validate_output(rendered: str, template_text: str):
    """Check if placeholders remain outside code blocks."""
    remaining = re.findall(r"\{[가-힣a-zA-Z_\s]+\}", rendered)
    code_blocks = re.findall(r"```[\s\S]*?```", rendered)
    actual: List[str] = []
    for ph in remaining:
        if not any(ph in block for block in code_blocks):
            actual.append(ph)
    return rendered, actual


def apply_dates(content: str) -> str:
    """Force created/updated placeholders to today's date."""
    today = datetime.today().strftime("%Y-%m-%d")
    content = re.sub(r"(?im)^(created\s*:\s*).*$", rf"\1{today}", content)
    content = re.sub(r"(?im)^(updated\s*:\s*).*$", rf"\1{today}", content)
    content = content.replace("YYYY-MM-DD", today)
    return content


def generate_single_doc(
    doc_type: str,
    template_text: str,
    chain_context: ChainContext,
    client,
    model: str,
) -> str:
    prior_docs = chain_context.get_prior_docs_text()
    doc_instruction = DOC_INSTRUCTIONS.get(doc_type, "")
    system = f"""너는 ATO 팀의 문서 자동화 에이전트다.

## 현재 생성할 문서: {doc_type}

## 문서별 지시사항
{doc_instruction}

## 공통 규칙
1. 템플릿의 모든 {{플레이스홀더}}를 실제 내용으로 대체하라.
2. {{중괄호}}로 감싸진 텍스트가 출력에 남아있으면 실패다.
3. 이전 문서의 내용을 복붙하지 말고, 참조하여 발전시켜라.
4. 이전 문서의 ID(F-xxx, UF-xxx 등)를 반드시 참조하라.
5. Mermaid 다이어그램을 적극 활용하라.
"""

    context_text = load_text_from_candidates(AI_CONTEXT_PATHS)
    playbook_text = load_text_from_candidates(AI_PLAYBOOK_PATHS)

    user = f"""## 입력 정보
- 기능명: {chain_context.input_config.feature_name}
- 요약: {chain_context.input_config.summary}
- 배경: {chain_context.input_config.background}
- 대상 사용자: {chain_context.input_config.target_user}
- 핵심 시나리오: {chain_context.input_config.scenarios}
- 성공 기준: {chain_context.input_config.success_criteria}

## 이전 문서들 (반드시 참조하여 발전시킬 것)
{prior_docs if prior_docs else "(첫 번째 문서이므로 없음)"}

## 템플릿
{template_text}

## 지시사항
위 템플릿을 기반으로 {doc_type} 문서를 생성하라.
이전 문서의 ID를 참조하고, 구체화 수준을 높여라.
"""

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system + "\n\n" + context_text + "\n\n" + playbook_text},
            {"role": "user", "content": user},
        ],
        temperature=0.3,
        max_tokens=4096,
    )
    result = resp.choices[0].message.content or template_text
    result, remaining = validate_output(result, template_text)
    if remaining:
        print(f"[WARNING] 남은 플레이스홀더: {remaining}")
    return result


def generate_documents(config: GenerationInput) -> Dict[str, object]:
    feature_dir = config.output_root / config.feature_name
    report_files: List[Dict[str, object]] = []
    feature_dir.mkdir(parents=True, exist_ok=True)

    client = get_llm_client()
    if not client:
        raise RuntimeError("LLM client not available. OPENAI_API_KEY와 모델 설정을 확인하세요.")

    chain_context = ChainContext(input_config=config, generated_docs={})

    for rel_output, template_name in DOC_CHAIN:
        doc_type = Path(rel_output).stem.upper()
        template_path = config.template_root / template_name
        output_path = feature_dir / rel_output
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")

        template_text = template_path.read_text(encoding="utf-8")
        generated = generate_single_doc(
            doc_type=doc_type,
            template_text=template_text,
            chain_context=chain_context,
            client=client,
            model=DEFAULT_MODEL,
        )

        generated = apply_dates(generated)
        deduped, dup_count = deduplicate_text(generated, config.dedup_threshold)
        deduped = apply_dates(deduped)

        output_path.write_text(deduped, encoding="utf-8")
        chain_context.generated_docs[doc_type] = deduped
        prior_docs_for_report = chain_context.get_prior_docs_text()

        report_files.append(
            {
                "doc": rel_output,
                "template": str(template_path),
                "path": str(output_path),
                "duplicates_removed": dup_count,
                "prior_docs_len": len(prior_docs_for_report),
            }
        )

    return {
        "feature": config.feature_name,
        "output_root": str(feature_dir),
        "dedup_threshold": config.dedup_threshold,
        "files": report_files,
        "total_count": len(chain_context.generated_docs),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate docs from templates (LLM serial chain).")
    parser.add_argument("--feature-name", required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--background", required=True)
    parser.add_argument("--target-user", required=True)
    parser.add_argument("--scenarios", required=True)
    parser.add_argument("--success-criteria", required=True)
    parser.add_argument("--author", default="AI Agent")
    parser.add_argument("--template-root", default="requirement/templates")
    parser.add_argument("--output-root", default="requirement/features")
    parser.add_argument("--dedup-threshold", type=float, default=DEFAULT_DEDUP_THRESHOLD)
    parser.add_argument("--json", action="store_true", help="Print JSON report")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = GenerationInput(
        feature_name=args.feature_name,
        summary=args.summary,
        background=args.background,
        target_user=args.target_user,
        scenarios=args.scenarios,
        success_criteria=args.success_criteria,
        author=args.author,
        template_root=Path(args.template_root),
        output_root=Path(args.output_root),
        dedup_threshold=args.dedup_threshold,
    )
    report = generate_documents(config)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"[ok] generated {len(report['files'])} docs at {report['output_root']}")


if __name__ == "__main__":
    main()
