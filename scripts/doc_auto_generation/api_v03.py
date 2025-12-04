"""
Ver03 FastAPI 백엔드

웹 기반 문서 생성 API
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .generate_docs_v2 import DocumentGeneratorV2, GenerationInputV2
from .llm_providers import LLMConfig
from .stage_configs import PipelineStage, get_pipeline_config


# ==================== Request/Response Models ====================


class UserInputRequest(BaseModel):
    """사용자 입력"""

    project_name: str
    description: str
    target_users: str
    key_features: List[str]
    business_goals: str
    constraints: Optional[str] = None
    additional_notes: Optional[str] = None


class GenerationConfig(BaseModel):
    """생성 설정"""

    llm_provider: str = "openai"  # "openai" | "gemini" | "claude"
    llm_model: Optional[str] = None
    pipeline_mode: str = "full"  # "full" | "compact"
    qa_iterations: int = 2
    until_stage: Optional[str] = None


class GenerationRequest(BaseModel):
    """문서 생성 요청"""

    user_input: UserInputRequest
    config: GenerationConfig


class StageInfo(BaseModel):
    """단계 정보"""

    stage: str
    name: str
    description: str
    status: str  # "pending" | "in_progress" | "completed" | "failed"
    output_path: Optional[str] = None
    error: Optional[str] = None
    token_estimate: int = 0


class GenerationResponse(BaseModel):
    """생성 응답"""

    request_id: str
    status: str  # "pending" | "in_progress" | "completed" | "failed"
    stages: List[StageInfo]
    error: Optional[str] = None


class PipelineInfo(BaseModel):
    """파이프라인 정보"""

    mode: str
    stages: List[Dict[str, Any]]


# ==================== FastAPI Setup ====================


def create_app(template_root: Path, output_root: Path) -> FastAPI:
    """FastAPI 앱 생성"""

    app = FastAPI(
        title="Doc Generator API v03",
        description="자동 문서 생성 API",
        version="0.3.0",
    )

    # 상태 관리
    generation_jobs: Dict[str, Dict[str, Any]] = {}

    # ==================== Routes ====================

    @app.get("/health")
    async def health():
        """헬스 체크"""
        return {"status": "ok", "version": "0.3.0"}

    @app.get("/pipelines")
    async def get_pipelines():
        """사용 가능한 파이프라인 조회"""
        pipelines = {}

        for mode in ["full", "compact"]:
            config = get_pipeline_config(mode)
            stages = [
                {
                    "stage": stage.stage.value,
                    "name": stage.name,
                    "description": stage.description,
                    "required": stage.required,
                }
                for stage in config
            ]
            pipelines[mode] = stages

        return {"pipelines": pipelines}

    @app.post("/generate")
    async def generate_documents(request: GenerationRequest) -> Dict[str, str]:
        """
        문서 생성 시작

        비동기 작업을 시작하고 request_id 반환
        """
        import uuid

        request_id = str(uuid.uuid4())

        # 초기 상태 설정
        generation_jobs[request_id] = {
            "status": "pending",
            "request": request,
            "stages": [],
            "error": None,
            "created_at": None,
        }

        # 비동기 작업 시작
        asyncio.create_task(_run_generation(request_id, request, template_root, output_root, generation_jobs))

        return {"request_id": request_id, "status": "pending"}

    @app.get("/generate/{request_id}/status")
    async def get_generation_status(request_id: str) -> GenerationResponse:
        """생성 상태 조회"""
        if request_id not in generation_jobs:
            raise HTTPException(status_code=404, detail="요청을 찾을 수 없습니다.")

        job = generation_jobs[request_id]
        return GenerationResponse(
            request_id=request_id,
            status=job["status"],
            stages=job["stages"],
            error=job.get("error"),
        )

    @app.get("/generate/{request_id}/output")
    async def get_generation_output(request_id: str, stage: Optional[str] = None) -> Dict[str, Any]:
        """생성된 문서 조회"""
        if request_id not in generation_jobs:
            raise HTTPException(status_code=404, detail="요청을 찾을 수 없습니다.")

        job = generation_jobs[request_id]

        if job["status"] != "completed":
            raise HTTPException(status_code=400, detail="생성이 완료되지 않았습니다.")

        feature_name = job["request"].user_input.project_name
        output_dir = output_root / feature_name

        if not output_dir.exists():
            raise HTTPException(status_code=404, detail="출력 디렉토리가 없습니다.")

        # 모든 문서 또는 특정 단계 문서 조회
        results = {}

        if stage:
            # 특정 단계 문서
            for root, dirs, files in output_dir.walk():
                for file in files:
                    if file.endswith(".md"):
                        file_path = root / file
                        relative_path = file_path.relative_to(output_dir)
                        if stage.lower() in relative_path.as_posix().lower():
                            results[relative_path.as_posix()] = file_path.read_text(encoding="utf-8")
        else:
            # 모든 문서
            for root, dirs, files in output_dir.walk():
                for file in files:
                    if file.endswith(".md"):
                        file_path = root / file
                        relative_path = file_path.relative_to(output_dir)
                        results[relative_path.as_posix()] = file_path.read_text(encoding="utf-8")

        return {
            "request_id": request_id,
            "feature_name": feature_name,
            "documents": results,
        }

    @app.delete("/generate/{request_id}")
    async def cancel_generation(request_id: str):
        """생성 작업 취소"""
        if request_id not in generation_jobs:
            raise HTTPException(status_code=404, detail="요청을 찾을 수 없습니다.")

        job = generation_jobs[request_id]

        if job["status"] in ["completed", "failed"]:
            raise HTTPException(status_code=400, detail="이미 완료된 작업은 취소할 수 없습니다.")

        job["status"] = "cancelled"
        return {"request_id": request_id, "status": "cancelled"}

    return app


# ==================== Background Tasks ====================


async def _run_generation(
    request_id: str,
    request: GenerationRequest,
    template_root: Path,
    output_root: Path,
    jobs: Dict[str, Dict[str, Any]],
):
    """백그라운드에서 문서 생성 실행"""
    import traceback
    try:
        job = jobs[request_id]
        job["status"] = "in_progress"

        # LLM 설정
        try:
            llm_config = LLMConfig.from_env(
                provider=request.config.llm_provider,
                model=request.config.llm_model,
            )
        except ValueError as e:
            job["status"] = "failed"
            job["error"] = f"LLM 설정 오류: {str(e)}"
            return

        # 사용자 입력을 딕셔너리로 변환
        user_input = {
            "project_name": request.user_input.project_name,
            "description": request.user_input.description,
            "target_users": request.user_input.target_users,
            "key_features": request.user_input.key_features,
            "business_goals": request.user_input.business_goals,
            "constraints": request.user_input.constraints or "",
            "additional_notes": request.user_input.additional_notes or "",
        }

        # 생성 입력 설정
        until_stage = None
        if request.config.until_stage:
            try:
                until_stage = PipelineStage[request.config.until_stage.upper()]
            except KeyError:
                pass

        gen_input = GenerationInputV2(
            user_input=user_input,
            llm_config=llm_config,
            output_root=output_root,
            feature_name=request.user_input.project_name,
            template_root=template_root,
            pipeline_mode=request.config.pipeline_mode,
            qa_iterations=request.config.qa_iterations,
            until_stage=until_stage,
        )

        # 문서 생성기 초기화
        generator = DocumentGeneratorV2(gen_input)

        # 초기 단계 상태 설정
        pipeline_config = get_pipeline_config(request.config.pipeline_mode)
        job["stages"] = [
            StageInfo(
                stage=stage.stage.value,
                name=stage.name,
                description=stage.description,
                status="pending",
            ).dict()
            for stage in pipeline_config
        ]

        # 생성 실행
        results = generator.generate_all()

        # 결과 반영
        job["status"] = "completed"

        # 단계별 상태 업데이트
        for i, stage_info in enumerate(job["stages"]):
            stage_info["status"] = "completed"
            stage_info["token_estimate"] = results.get("total_tokens", 0) // len(job["stages"])

    except Exception as e:
        job["status"] = "failed"
        job["error"] = str(e)
        print(f"❌ 생성 실패 ({request_id}): {str(e)}")
