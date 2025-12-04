"""
Simple runner to execute doc generation followed by pytest for this feature.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.doc_auto_generation.generate_docs import GenerationInput, generate_documents  # noqa: E402


def run_generation() -> None:
    config = GenerationInput(
        feature_name="doc-auto-generation",
        summary="여섯 필드 입력으로 문서 체인을 자동 생성",
        background="템플릿 기반 문서 자동화를 검증",
        target_user="AI PX",
        scenarios="단일 요청으로 PRD~TDD 생성",
        success_criteria="1회 요청으로 모든 문서 생성",
    )
    report = generate_documents(config)
    print(f"[gen] created {len(report['files'])} docs under {report['output_root']}")


def run_pytest(pytest_args: list[str] | None = None) -> None:
    args = ["pytest"]
    if pytest_args:
        args.extend(pytest_args)
    subprocess.check_call(args)


def main() -> None:
    run_generation()
    tests_path = Path("tests/doc_auto_generation")
    if tests_path.exists():
        run_pytest([str(tests_path)])
    else:
        print("[warn] tests path not found, skipping pytest")


if __name__ == "__main__":
    main()
