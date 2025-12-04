from __future__ import annotations

import sys
from pathlib import Path

from fastapi import APIRouter, HTTPException

from .schemas import (
    DocgenRequest,
    DocgenRequestV2,
    DocgenResponse,
    DocgenResponseV2,
    GeneratedFile,
    StageFile,
)
from .validators import ValidationError, validate_user_input

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.doc_auto_generation.generate_docs import GenerationInput, generate_documents  # noqa: E402
from scripts.doc_auto_generation.generate_docs_v2 import generate_documents_v2  # noqa: E402

router = APIRouter(prefix="/api/doc_auto_generation", tags=["doc-auto-generation"])


# Ver01 엔드포인트 (하위 호환성 유지)
@router.post("/execute", response_model=DocgenResponse)
async def execute(payload: DocgenRequest) -> DocgenResponse:
    """Ver01 문서 생성 (CLI 방식)"""
    try:
        config = GenerationInput(
            feature_name=payload.feature_name,
            summary=payload.summary,
            background=payload.background,
            target_user=payload.target_user,
            scenarios=payload.scenarios,
            success_criteria=payload.success_criteria,
            author="Doc Agent",
        )
        report = generate_documents(config)
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=400, detail=str(exc))

    files = []
    for item in report.get("files", []):
        path_item = Path(item["path"])
        content = path_item.read_text(encoding="utf-8") if path_item.exists() else ""
        files.append(
            GeneratedFile(
                name=path_item.name,
                path=str(path_item),
                content=content,
            )
        )

    return DocgenResponse(result=files)


# Ver02 엔드포인트
@router.post("/v2/execute", response_model=DocgenResponseV2)
async def execute_v2(payload: DocgenRequestV2) -> DocgenResponseV2:
    """Ver02 문서 생성 (YAML 기반, QA 자문자답)"""
    try:
        # 입력 검증
        validate_user_input(payload.user_input)

        # 문서 생성
        report = generate_documents_v2(
            user_input=payload.user_input,
            llm_provider=payload.llm_provider,
            llm_model=payload.llm_model,
            pipeline_mode=payload.pipeline_mode,
            qa_iterations=payload.qa_iterations,
            until_stage=payload.until_stage,
        )

        # 응답 변환
        stage_files = [
            StageFile(
                stage=f["stage"],
                name=f["name"],
                path=f["path"],
                tokens=f["tokens"],
                qa_count=f["qa_count"],
            )
            for f in report["files"]
        ]

        return DocgenResponseV2(
            feature=report["feature"],
            output_root=report["output_root"],
            pipeline_mode=report["pipeline_mode"],
            qa_iterations=report["qa_iterations"],
            files=stage_files,
            total_tokens=report["total_tokens"],
            total_count=report["total_count"],
            timestamp=report["timestamp"],
        )

    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=f"입력 검증 실패:\n{exc}")
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=400, detail=str(exc))
