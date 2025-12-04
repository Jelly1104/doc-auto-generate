from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, field_validator


# Ver01 스키마 (하위 호환성 유지)
class DocgenRequest(BaseModel):
    feature_name: str
    summary: str
    background: str
    target_user: str
    scenarios: str
    success_criteria: str

    @field_validator(
        "feature_name",
        "summary",
        "background",
        "target_user",
        "scenarios",
        "success_criteria",
    )
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("빈 값은 허용되지 않습니다")
        return v.strip()


class GeneratedFile(BaseModel):
    name: str
    path: str
    content: str


class DocgenResponse(BaseModel):
    result: List[GeneratedFile]


# Ver02 스키마
class DocgenRequestV2(BaseModel):
    """Ver02 문서 생성 요청 (YAML 기반)"""

    user_input: Dict[str, Any]
    llm_provider: str = "gemini"
    llm_model: Optional[str] = None
    pipeline_mode: str = "full"
    qa_iterations: int = 2
    until_stage: Optional[str] = None

    @field_validator("user_input")
    @classmethod
    def validate_user_input(cls, v: Dict) -> Dict:
        """사용자 입력 기본 검증"""
        if not v:
            raise ValueError("user_input은 비어있을 수 없습니다")

        required = ["app_name", "problem", "target", "features", "constraints"]
        for field in required:
            if field not in v:
                raise ValueError(f"필수 필드 누락: {field}")

        return v

    @field_validator("llm_provider")
    @classmethod
    def validate_provider(cls, v: str) -> str:
        """Provider 검증"""
        if v not in ["gemini", "openai"]:
            raise ValueError("llm_provider는 'gemini' 또는 'openai'만 가능합니다")
        return v

    @field_validator("pipeline_mode")
    @classmethod
    def validate_mode(cls, v: str) -> str:
        """파이프라인 모드 검증"""
        if v not in ["full", "optimized"]:
            raise ValueError("pipeline_mode는 'full' 또는 'optimized'만 가능합니다")
        return v

    @field_validator("qa_iterations")
    @classmethod
    def validate_qa(cls, v: int) -> int:
        """QA 반복 횟수 검증"""
        if v < 0 or v > 5:
            raise ValueError("qa_iterations는 0~5 사이여야 합니다")
        return v


class StageFile(BaseModel):
    """단계별 파일 정보"""

    stage: str
    name: str
    path: str
    tokens: int
    qa_count: int


class DocgenResponseV2(BaseModel):
    """Ver02 문서 생성 응답"""

    feature: str
    output_root: str
    pipeline_mode: str
    qa_iterations: int
    files: List[StageFile]
    total_tokens: int
    total_count: int
    timestamp: str
