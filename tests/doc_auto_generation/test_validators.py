"""
Validators 테스트
"""
import pytest

from src.backend.features.doc_auto_generation.validators import (
    InputValidator,
    ValidationError,
    validate_user_input,
)


@pytest.fixture
def valid_input():
    """유효한 사용자 입력"""
    return {
        "app_name": "TestApp",
        "one_liner": "테스트 앱 설명입니다",
        "problem": {
            "user_pain": ["불편1", "불편2", "불편3"],
            "existing_alternatives_limit": "기존 대안의 한계",
        },
        "target": {
            "primary": {
                "age": "30대",
                "job": "개발자",
                "context": "업무 중",
                "pain_point": "시간 부족",
            },
            "motivation": "효율성 향상",
        },
        "features": {
            "must_have": [
                {"name": "기능1", "description": "설명1"},
                {"name": "기능2", "description": "설명2"},
                {"name": "기능3", "description": "설명3"},
            ]
        },
        "constraints": {"platform": "Web", "budget": "1000만원", "timeline": "2개월"},
    }


def test_validate_valid_input(valid_input):
    """유효한 입력 검증"""
    assert validate_user_input(valid_input) is True


def test_validate_missing_required_field():
    """필수 필드 누락"""
    invalid_input = {"app_name": "Test"}

    with pytest.raises(ValidationError):
        validate_user_input(invalid_input)


def test_validate_app_name_too_short():
    """앱 이름 너무 짧음"""
    invalid_input = {
        "app_name": "A",
        "one_liner": "설명" * 5,
        "problem": {"user_pain": ["불편1", "불편2"], "existing_alternatives_limit": "한계"},
        "target": {
            "primary": {"age": "30", "job": "dev", "context": "work", "pain_point": "time"},
            "motivation": "효율",
        },
        "features": {
            "must_have": [
                {"name": "f1", "description": "d1"},
                {"name": "f2", "description": "d2"},
                {"name": "f3", "description": "d3"},
            ]
        },
        "constraints": {"platform": "Web", "budget": "100", "timeline": "1m"},
    }

    with pytest.raises(ValidationError, match="app_name은 최소 2자"):
        validate_user_input(invalid_input)


def test_validate_problem_insufficient_pains(valid_input):
    """user_pain 부족"""
    valid_input["problem"]["user_pain"] = ["불편1"]

    with pytest.raises(ValidationError, match="problem.user_pain은 최소 2개"):
        validate_user_input(valid_input)


def test_validate_features_insufficient_must_have(valid_input):
    """must_have 기능 부족"""
    valid_input["features"]["must_have"] = [
        {"name": "기능1", "description": "설명1"},
        {"name": "기능2", "description": "설명2"},
    ]

    with pytest.raises(ValidationError, match="features.must_have는 최소 3개"):
        validate_user_input(valid_input)


def test_validate_target_missing_primary_field(valid_input):
    """target.primary 필드 누락"""
    del valid_input["target"]["primary"]["age"]

    with pytest.raises(ValidationError, match="target.primary.age가 필요"):
        validate_user_input(valid_input)


def test_validate_constraints_missing_field(valid_input):
    """constraints 필드 누락"""
    del valid_input["constraints"]["platform"]

    with pytest.raises(ValidationError, match="constraints.platform이 필요"):
        validate_user_input(valid_input)


def test_input_validator_accumulate_errors():
    """여러 에러 누적"""
    invalid_input = {"app_name": "A"}

    validator = InputValidator()

    with pytest.raises(ValidationError) as exc_info:
        validator.validate(invalid_input)

    # 여러 에러가 포함되어야 함
    error_message = str(exc_info.value)
    assert "필수 필드 누락" in error_message
    assert "app_name은 최소 2자" in error_message
