"""
Ver02 메인 파이프라인

Ver02 주요 기능:
- YAML 입력 지원
- 멀티 LLM Provider (Gemini/OpenAI)
- QA 자문자답
- 단계별 실행 제어
- Ver01 하위 호환성 유지
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from dotenv import load_dotenv

from .llm_providers import LLMConfig, get_provider
from .qa_engine import QAEngine, QAQuestion
from .stage_configs import PipelineStage, StageConfig, get_pipeline_config

load_dotenv()

# AI_CONTEXT, AI_Playbook 경로
AI_CONTEXT_PATHS = [
    Path("/Users/m2-mini/Desktop/eunah/templates/AI_CONTEXT.md"),
    Path("AI_CONTEXT.md"),
]
AI_PLAYBOOK_PATHS = [
    Path("/Users/m2-mini/Desktop/eunah/templates/AI_Playbook.md"),
    Path("AI_Playbook.md"),
]


def load_text_from_candidates(paths: List[Path]) -> str:
    """파일 경로 후보에서 텍스트 로드"""
    for path in paths:
        if path.exists():
            try:
                return path.read_text(encoding="utf-8")
            except Exception:
                continue
    return ""


class GenerationInputV2:
    """Ver02 입력 설정"""

    def __init__(
        self,
        user_input: Dict,
        llm_config: LLMConfig,
        output_root: Path,
        feature_name: str,
        template_root: Path,
        pipeline_mode: str = "full",
        qa_iterations: int = 2,
        until_stage: Optional[PipelineStage] = None,
    ):
        self.user_input = user_input
        self.llm_config = llm_config
        self.output_root = output_root
        self.feature_name = feature_name
        self.template_root = template_root
        self.pipeline_mode = pipeline_mode
        self.qa_iterations = qa_iterations
        self.until_stage = until_stage


class StageResult:
    """단계별 결과"""

    def __init__(
        self,
        stage: PipelineStage,
        content: str,
        qa_results: List,
        token_estimate: int,
        output_path: Path,
    ):
        self.stage = stage
        self.content = content
        self.qa_results = qa_results
        self.token_estimate = token_estimate
        self.output_path = output_path


class DocumentGeneratorV2:
    """Ver02 문서 생성기"""

    def __init__(self, config: GenerationInputV2):
        self.config = config

        # LLM Provider 초기화
        print(f"🔧 LLM Provider 초기화: {config.llm_config.provider} ({config.llm_config.model})")
        self.llm = get_provider(config.llm_config)

        # 연결 검증
        if not self.llm.validate_connection():
            raise RuntimeError(f"{config.llm_config.provider} 연결 실패. API 키를 확인하세요.")
        print("   ✅ 연결 성공\n")

        # QA Engine 초기화
        self.qa_engine = QAEngine(self.llm, max_iterations=config.qa_iterations)

        # 파이프라인 설정 로드
        self.pipeline = get_pipeline_config(config.pipeline_mode)

        # 결과 저장
        self.results: Dict[PipelineStage, StageResult] = {}

        # AI Context 로드
        self.ai_context = load_text_from_candidates(AI_CONTEXT_PATHS)
        self.ai_playbook = load_text_from_candidates(AI_PLAYBOOK_PATHS)

    def generate_all(self) -> Dict[str, Any]:
        """전체 파이프라인 실행"""

        print(f"\n{'='*60}")
        print(f"🚀 Ver02 문서 생성 파이프라인 시작")
        print(f"{'='*60}")
        print(f"   기능명: {self.config.feature_name}")
        print(f"   모드: {self.config.pipeline_mode}")
        print(f"   QA 반복: {self.config.qa_iterations}회")
        print(f"   출력: {self.config.output_root / self.config.feature_name}")
        print(f"{'='*60}\n")

        stages_to_run = self._get_stages_to_run()

        for i, stage_config in enumerate(stages_to_run, 1):
            print(f"\n[{i}/{len(stages_to_run)}] {stage_config.name}")
            print("-" * 60)

            result = self._generate_stage(stage_config)
            self.results[stage_config.stage] = result

            print(f"✅ 완료")
            print(f"   - 토큰: ~{result.token_estimate:,}")
            print(f"   - QA: {len(result.qa_results)}회")
            print(f"   - 출력: {result.output_path}")

        return self._compile_report()

    def _get_stages_to_run(self) -> List[StageConfig]:
        """실행할 단계 목록 반환"""
        if self.config.until_stage:
            # 특정 단계까지만
            idx = next(
                (i for i, s in enumerate(self.pipeline) if s.stage == self.config.until_stage),
                None,
            )
            if idx is None:
                raise ValueError(f"단계를 찾을 수 없습니다: {self.config.until_stage}")
            return self.pipeline[: idx + 1]
        return self.pipeline

    def _generate_stage(self, stage_config: StageConfig) -> StageResult:
        """단일 단계 생성"""

        # 1. 컨텍스트 구성 (이전 단계 결과)
        context = self._build_context(stage_config)

        # 2. 템플릿 로드
        template = self._load_template(stage_config.template_file)

        # 3. 초기 생성
        print(f"   📝 초기 문서 생성 중...")
        initial_content = self._generate_initial(stage_config, template, context)

        # 4. QA 검증
        if self.config.qa_iterations > 0:
            print(f"   🔍 QA 검증 중 ({self.config.qa_iterations}회)...")
            qa_questions = [QAQuestion(q, context, priority=i + 1) for i, q in enumerate(stage_config.qa_questions)]

            improved_content, qa_results = self.qa_engine.run_qa_cycle(
                initial_content, qa_questions, context, stage_config.name
            )
        else:
            improved_content = initial_content
            qa_results = []

        # 5. 최종 정제
        print(f"   ✨ 최종 정제 중...")
        final_content = self.qa_engine.finalize_content(improved_content, stage_config.name)

        # 6. 날짜 자동 적용
        final_content = self._apply_dates(final_content)

        # 7. 파일 저장
        output_path = self._save_output(stage_config, final_content)

        return StageResult(
            stage=stage_config.stage,
            content=final_content,
            qa_results=qa_results,
            token_estimate=self.llm.estimate_tokens(final_content),
            output_path=output_path,
        )

    def _build_context(self, stage_config: StageConfig) -> str:
        """컨텍스트 구성"""
        context_parts = []

        # 사용자 입력
        context_parts.append("## 사용자 입력")
        context_parts.append(yaml.dump(self.config.user_input, allow_unicode=True, default_flow_style=False))

        # 이전 단계 결과
        if stage_config.dependencies:
            context_parts.append("\n## 이전 단계 문서")
            for dep_stage in stage_config.dependencies:
                if dep_stage in self.results:
                    result = self.results[dep_stage]
                    context_parts.append(f"\n### {result.stage.value.upper()}")
                    # 전체 내용 대신 요약 전달 (토큰 절감)
                    context_parts.append(self._summarize_content(result.content))

        return "\n\n".join(context_parts)

    def _load_template(self, template_file: str) -> str:
        """템플릿 로드"""
        template_path = self.config.template_root / template_file
        if not template_path.exists():
            raise FileNotFoundError(f"템플릿을 찾을 수 없습니다: {template_path}")

        return template_path.read_text(encoding="utf-8")

    def _generate_initial(self, stage_config: StageConfig, template: str, context: str) -> str:
        """초기 문서 생성"""

        system_prompt = f"""너는 ATO 팀의 문서 자동화 에이전트다.

## 현재 생성할 문서
{stage_config.name}

## 목적
{stage_config.description}

## 공통 규칙
1. 템플릿의 모든 {{플레이스홀더}}를 실제 내용으로 대체하라.
2. 이전 문서의 ID(F-xxx, UF-xxx 등)를 반드시 참조하라.
3. Mermaid 다이어그램을 적극 활용하라.
4. 모호한 표현 대신 구체적이고 측정 가능한 표현을 사용하라.

## AI_CONTEXT
{self.ai_context}

## AI_Playbook
{self.ai_playbook}
"""

        user_prompt = f"""## 컨텍스트
{context}

## 템플릿
{template}

## 지시사항
위 템플릿을 기반으로 {stage_config.name} 문서를 생성하라.
이전 문서의 ID를 참조하고, 구체화 수준을 높여라.

앱 이름: {self.config.user_input.get('app_name', '앱')}
생성일: {datetime.now().strftime('%Y-%m-%d')}
"""

        return self.llm.generate(user_prompt, system=system_prompt, max_tokens=8000)

    def _summarize_content(self, content: str, max_lines: int = 50) -> str:
        """내용 요약 (토큰 절감)"""
        lines = content.split("\n")
        if len(lines) <= max_lines:
            return content

        # 앞부분 + 뒷부분
        return "\n".join(lines[: max_lines // 2] + ["...(중략)..."] + lines[-max_lines // 2 :])

    def _apply_dates(self, content: str) -> str:
        """날짜 자동 적용"""
        import re

        today = datetime.today().strftime("%Y-%m-%d")
        content = re.sub(r"(?im)^(created\s*:\s*).*$", rf"\1{today}", content)
        content = re.sub(r"(?im)^(updated\s*:\s*).*$", rf"\1{today}", content)
        content = content.replace("YYYY-MM-DD", today)
        return content

    def _save_output(self, stage_config: StageConfig, content: str) -> Path:
        """파일 저장"""
        feature_dir = self.config.output_root / self.config.feature_name
        output_path = feature_dir / stage_config.output_file

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")

        return output_path

    def _compile_report(self) -> Dict[str, Any]:
        """최종 리포트 생성"""
        report_files = []
        total_tokens = 0

        for stage, result in self.results.items():
            report_files.append(
                {
                    "stage": stage.value,
                    "name": stage.name,
                    "path": str(result.output_path),
                    "tokens": result.token_estimate,
                    "qa_count": len(result.qa_results),
                }
            )
            total_tokens += result.token_estimate

        print(f"\n{'='*60}")
        print(f"📊 생성 완료 요약")
        print(f"{'='*60}")
        print(f"   총 단계: {len(self.results)}")
        print(f"   총 토큰: ~{total_tokens:,}")
        print(f"   출력 디렉토리: {self.config.output_root / self.config.feature_name}")
        print(f"{'='*60}\n")

        return {
            "feature": self.config.feature_name,
            "output_root": str(self.config.output_root / self.config.feature_name),
            "pipeline_mode": self.config.pipeline_mode,
            "qa_iterations": self.config.qa_iterations,
            "files": report_files,
            "total_tokens": total_tokens,
            "total_count": len(self.results),
            "timestamp": datetime.now().isoformat(),
        }


def generate_documents_v2(
    yaml_path: Optional[str] = None,
    user_input: Optional[Dict] = None,
    llm_provider: str = "gemini",
    llm_model: Optional[str] = None,
    output_dir: str = "requirement/features",
    template_dir: str = "requirement/templates",
    pipeline_mode: str = "full",
    qa_iterations: int = 2,
    until_stage: Optional[str] = None,
    **kwargs,
) -> Dict:
    """
    Ver02 메인 엔트리포인트

    Args:
        yaml_path: 사용자 입력 YAML 파일 경로
        user_input: 직접 전달된 사용자 입력 (YAML 대신)
        llm_provider: "gemini" | "openai"
        llm_model: 모델명 (None이면 기본값)
        output_dir: 출력 디렉토리
        template_dir: 템플릿 디렉토리
        pipeline_mode: "full" | "optimized"
        qa_iterations: QA 반복 횟수
        until_stage: 특정 단계까지만 실행
        **kwargs: 추가 옵션

    Returns:
        생성 결과 리포트
    """
    # YAML 또는 직접 입력 로드
    if yaml_path:
        with open(yaml_path, "r", encoding="utf-8") as f:
            user_input_data = yaml.safe_load(f)
    elif user_input:
        user_input_data = user_input
    else:
        raise ValueError("yaml_path 또는 user_input 중 하나는 필수입니다.")

    # LLM 설정
    llm_config = LLMConfig.from_env(llm_provider, llm_model)

    # until_stage 처리
    until_stage_enum = None
    if until_stage:
        try:
            until_stage_enum = PipelineStage(until_stage)
        except ValueError as e:
            raise ValueError(f"존재하지 않는 단계: {until_stage}") from e

    # GenerationInput 생성
    config = GenerationInputV2(
        user_input=user_input_data,
        llm_config=llm_config,
        output_root=Path(output_dir),
        feature_name=user_input_data.get("app_name", "unknown"),
        template_root=Path(template_dir),
        pipeline_mode=pipeline_mode,
        qa_iterations=qa_iterations,
        until_stage=until_stage_enum,
    )

    # 생성 실행
    generator = DocumentGeneratorV2(config)
    return generator.generate_all()


def main() -> None:
    """CLI 엔트리포인트"""
    parser = argparse.ArgumentParser(description="Ver02 문서 자동 생성 파이프라인")

    # 입력
    parser.add_argument("--yaml", type=str, help="사용자 입력 YAML 파일 경로")

    # LLM 설정
    parser.add_argument(
        "--provider",
        type=str,
        choices=["gemini", "openai"],
        default="gemini",
        help="LLM Provider (기본값: gemini)",
    )
    parser.add_argument("--model", type=str, help="LLM 모델명 (기본값: provider별 기본 모델)")

    # 파이프라인 설정
    parser.add_argument(
        "--mode",
        type=str,
        choices=["full", "optimized"],
        default="full",
        help="파이프라인 모드 (full: 9단계, optimized: 4단계)",
    )
    parser.add_argument(
        "--until",
        type=str,
        help="특정 단계까지만 실행 (예: prd, ia, sdd)",
    )
    parser.add_argument(
        "--qa-iterations",
        type=int,
        default=2,
        help="QA 반복 횟수 (기본값: 2)",
    )

    # 출력
    parser.add_argument(
        "--output",
        type=str,
        default="requirement/features",
        help="출력 디렉토리 (기본값: requirement/features)",
    )
    parser.add_argument(
        "--template",
        type=str,
        default="requirement/templates",
        help="템플릿 디렉토리 (기본값: requirement/templates)",
    )

    # 리포트
    parser.add_argument("--json", action="store_true", help="JSON 형식으로 리포트 출력")

    args = parser.parse_args()

    # YAML 파일 필수 확인
    if not args.yaml:
        print("❌ --yaml 옵션이 필요합니다.")
        print("   예: python -m scripts.doc_auto_generation.generate_docs_v2 --yaml input.yaml")
        return

    try:
        report = generate_documents_v2(
            yaml_path=args.yaml,
            llm_provider=args.provider,
            llm_model=args.model,
            output_dir=args.output,
            template_dir=args.template,
            pipeline_mode=args.mode,
            qa_iterations=args.qa_iterations,
            until_stage=args.until,
        )

        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))

    except Exception as e:
        print(f"\n❌ 에러 발생: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
