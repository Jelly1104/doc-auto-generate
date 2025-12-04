"""
문서 생성 단계별 설정 (Ver02)

Ver02에서는 9단계(Ver01 호환) 또는 4단계(통합) 선택 가능
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List


class PipelineStage(Enum):
    """파이프라인 단계"""

    FEATURE_REQUEST = "feature_request"
    PRD = "prd"
    IA = "ia"
    USERFLOW = "userflow"
    WIREFRAME = "wireframe"
    STORYBOARD = "storyboard"
    SDD = "sdd"
    API = "api"
    TDD = "tdd"


@dataclass
class StageConfig:
    """단계 설정"""

    stage: PipelineStage
    name: str
    description: str
    dependencies: List[PipelineStage]  # 의존하는 이전 단계
    template_file: str
    output_file: str  # 출력 파일명 (상대 경로 포함)
    qa_questions: List[str]
    required: bool = True  # Must-have 단계 여부


# 9단계 전체 (Ver01 호환, Ver02 기본)
NINE_STAGE_PIPELINE: List[StageConfig] = [
    StageConfig(
        stage=PipelineStage.FEATURE_REQUEST,
        name="FEATURE_REQUEST (기능 요청서)",
        description="사용자 입력을 구조화된 기능 요청서로 변환",
        dependencies=[],
        template_file="FEATURE_REQUEST.md",
        output_file="planning/FEATURE_REQUEST.md",
        qa_questions=[
            "비즈니스 목표가 명확하게 정의되어 있나요?",
            "문제 해결이 시급한 이유가 드러나나요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.PRD,
        name="PRD (제품 요구사항 정의서)",
        description="기능 요구사항, 타깃 사용자, 성공 지표 정의",
        dependencies=[PipelineStage.FEATURE_REQUEST],
        template_file="PRD_TEMPLATE.md",
        output_file="planning/PRD.md",
        qa_questions=[
            "각 기능 요구사항에 F-001, F-002 등 고유 ID가 부여되어 있나요?",
            "Must-have 기능만으로 MVP 출시가 가능한가요?",
            "성공 기준이 정량적으로 측정 가능한가요?",
            "FEATURE_REQUEST의 내용을 단순 복붙하지 않고 구체화했나요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.IA,
        name="IA (정보 구조)",
        description="메뉴 계층, 화면 구조, 네비게이션 설계",
        dependencies=[PipelineStage.PRD],
        template_file="IA_TEMPLATE.md",
        output_file="planning/IA.md",
        qa_questions=[
            "PRD의 F-xxx를 참조하여 메뉴/화면 구조를 설계했나요?",
            "실제 URL 경로가 명시되어 있나요? (예: /doc-generation/request)",
            "각 메뉴가 어떤 F-xxx를 구현하는지 매핑되어 있나요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.USERFLOW,
        name="UserFlow (사용자 플로우)",
        description="사용자 시나리오를 상세 플로우로 변환",
        dependencies=[PipelineStage.PRD],
        template_file="USERFLOW_TEMPLATE.md",
        output_file="planning/UserFlow.md",
        qa_questions=[
            "Mermaid flowchart로 시각화되어 있나요?",
            "분기 조건 (if/else)과 예외/에러 흐름이 포함되어 있나요?",
            "각 플로우가 PRD의 어떤 시나리오를 구현하는지 명시되어 있나요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.WIREFRAME,
        name="Wireframe 요구사항",
        description="화면별 UI 요소, 레이아웃, 상태 정의",
        dependencies=[PipelineStage.IA, PipelineStage.USERFLOW],
        template_file="WIREFRAME_REQ_TEMPLATE.md",
        output_file="design/Wireframe_REQ.md",
        qa_questions=[
            "각 화면이 어떤 F-xxx/UF-xxx를 구현하는지 매핑되어 있나요?",
            "필수 UI 요소와 상태(빈/로딩/에러)가 명시되어 있나요?",
            "반복 문구 대신 구체적 요소 이름을 사용했나요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.STORYBOARD,
        name="Storyboard 요구사항",
        description="인터랙션, 상태 변화, 전환 애니메이션 상세화",
        dependencies=[PipelineStage.WIREFRAME],
        template_file="STORYBOARD_REQ_TEMPLATE.md",
        output_file="design/Storyboard_REQ.md",
        qa_questions=[
            "상태 변화(기본/로딩/성공/에러)가 정의되어 있나요?",
            "전환 애니메이션과 조건이 명시되어 있나요?",
            "각 인터랙션이 어떤 기능 요구사항을 지원하는지 명시되어 있나요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.SDD,
        name="SDD (소프트웨어 설계서)",
        description="아키텍처, 모듈, 데이터 모델, 클래스 설계",
        dependencies=[PipelineStage.PRD, PipelineStage.STORYBOARD],
        template_file="SDD_TEMPLATE.md",
        output_file="development/SDD.md",
        qa_questions=[
            "PRD의 각 F-xxx가 어떤 모듈/클래스/함수로 구현되는지 매핑되어 있나요?",
            "실제 함수 시그니처 (입력 타입, 출력 타입, 예외)가 명시되어 있나요?",
            "Mermaid erDiagram으로 데이터 모델이 시각화되어 있나요?",
            "Mermaid sequenceDiagram으로 API 호출 흐름이 표현되어 있나요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.API,
        name="API 명세서",
        description="엔드포인트, 요청/응답, 에러 코드 정의",
        dependencies=[PipelineStage.SDD],
        template_file="API_TEMPLATE.md",
        output_file="development/API.md",
        qa_questions=[
            "SDD의 각 함수가 어떤 엔드포인트로 노출되는지 매핑되어 있나요?",
            "Request Body에 필드명, 타입, 필수 여부, 제약조건, 예시값이 있나요?",
            "Response Body에 성공/실패 케이스별 스키마가 정의되어 있나요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.TDD,
        name="TDD (테스트 설계서)",
        description="테스트 케이스, 시나리오, 검증 포인트 정의",
        dependencies=[PipelineStage.PRD, PipelineStage.SDD, PipelineStage.API],
        template_file="TDD_TEMPLATE.md",
        output_file="qa/TDD.md",
        qa_questions=[
            "PRD의 각 성공 기준이 어떤 테스트 케이스로 검증되는지 매핑되어 있나요?",
            "각 테스트 케이스에 구체적 입력값, 예상 출력, 검증 포인트가 명시되어 있나요?",
            "pytest 코드로 즉시 변환 가능한 수준의 구체성이 있나요?",
        ],
    ),
]

# 4단계 통합 (비용 최적화 모드)
FOUR_STAGE_PIPELINE: List[StageConfig] = [
    StageConfig(
        stage=PipelineStage.PRD,
        name="PRD 통합 (문제정의 + 요구사항)",
        description="FEATURE_REQUEST + PRD 통합",
        dependencies=[],
        template_file="PRD_TEMPLATE.md",
        output_file="planning/PRD.md",
        qa_questions=[
            "문제 정의와 기능 요구사항이 모두 포함되어 있나요?",
            "성공 지표가 측정 가능한가요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.IA,
        name="IA + Wireframe 통합",
        description="정보 구조 + 화면 요구사항 통합",
        dependencies=[PipelineStage.PRD],
        template_file="IA_TEMPLATE.md",
        output_file="design/IA_Wireframe.md",
        qa_questions=[
            "메뉴 구조와 화면별 UI 요소가 모두 정의되어 있나요?",
            "핵심 기능까지 3탭 이내로 접근 가능한가요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.SDD,
        name="SDD + API 통합",
        description="소프트웨어 설계 + API 명세 통합",
        dependencies=[PipelineStage.PRD, PipelineStage.IA],
        template_file="SDD_TEMPLATE.md",
        output_file="development/SDD_API.md",
        qa_questions=[
            "아키텍처 설계와 API 명세가 모두 포함되어 있나요?",
            "데이터 모델과 엔드포인트가 일관되게 정의되어 있나요?",
        ],
    ),
    StageConfig(
        stage=PipelineStage.TDD,
        name="TDD 간소화",
        description="핵심 테스트 케이스만 정의",
        dependencies=[PipelineStage.PRD, PipelineStage.SDD],
        template_file="TDD_TEMPLATE.md",
        output_file="qa/TDD.md",
        qa_questions=[
            "Must-have 기능에 대한 테스트 케이스가 정의되어 있나요?",
            "E2E 테스트 시나리오가 포함되어 있나요?",
        ],
    ),
]


def get_pipeline_config(mode: str = "full") -> List[StageConfig]:
    """
    파이프라인 설정 반환

    Args:
        mode: "full" (9단계, Ver01 호환) | "optimized" (4단계, 비용 절감)

    Returns:
        단계 설정 목록

    Raises:
        ValueError: 지원하지 않는 모드
    """
    if mode == "full":
        return NINE_STAGE_PIPELINE
    elif mode == "optimized":
        return FOUR_STAGE_PIPELINE
    else:
        raise ValueError(f"지원하지 않는 모드: {mode}. 'full' 또는 'optimized'를 사용하세요.")


def get_stage_by_name(stage_name: str, mode: str = "full") -> StageConfig:
    """
    이름으로 단계 설정 조회

    Args:
        stage_name: 단계 이름 (PipelineStage enum 값)
        mode: 파이프라인 모드

    Returns:
        단계 설정

    Raises:
        ValueError: 단계를 찾을 수 없음
    """
    pipeline = get_pipeline_config(mode)

    try:
        stage_enum = PipelineStage(stage_name)
    except ValueError as e:
        raise ValueError(f"존재하지 않는 단계: {stage_name}") from e

    for config in pipeline:
        if config.stage == stage_enum:
            return config

    raise ValueError(f"모드 '{mode}'에서 단계 '{stage_name}'를 찾을 수 없습니다.")
