"""
Ver02 입력 검증기

YAML 입력의 유효성 검증
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


class ValidationError(Exception):
    """검증 에러"""

    pass


class InputValidator:
    """입력 검증기"""

    REQUIRED_FIELDS = [
        "app_name",
        "one_liner",
        "problem",
        "target",
        "features",
        "constraints",
    ]

    def __init__(self):
        self.errors: List[str] = []

    def validate(self, user_input: Dict[str, Any]) -> bool:
        """
        사용자 입력 검증

        Args:
            user_input: YAML에서 로드된 사용자 입력

        Returns:
            검증 성공 여부

        Raises:
            ValidationError: 검증 실패 시
        """
        self.errors = []

        # 필수 필드 체크
        self._check_required_fields(user_input)

        # 각 섹션 검증
        self._validate_app_name(user_input.get("app_name"))
        self._validate_one_liner(user_input.get("one_liner"))
        self._validate_problem(user_input.get("problem"))
        self._validate_target(user_input.get("target"))
        self._validate_features(user_input.get("features"))
        self._validate_constraints(user_input.get("constraints"))

        if self.errors:
            raise ValidationError("\n".join([f"  - {e}" for e in self.errors]))

        return True

    def _check_required_fields(self, user_input: Dict) -> None:
        """필수 필드 확인"""
        for field in self.REQUIRED_FIELDS:
            if field not in user_input or not user_input[field]:
                self.errors.append(f"필수 필드 누락: {field}")

    def _validate_app_name(self, app_name: Optional[str]) -> None:
        """앱 이름 검증"""
        if not app_name:
            return

        if len(app_name) < 2:
            self.errors.append("app_name은 최소 2자 이상이어야 합니다.")

        if len(app_name) > 50:
            self.errors.append("app_name은 50자 이하여야 합니다.")

    def _validate_one_liner(self, one_liner: Optional[str]) -> None:
        """한 줄 설명 검증"""
        if not one_liner:
            return

        if len(one_liner) < 10:
            self.errors.append("one_liner는 최소 10자 이상이어야 합니다.")

        if len(one_liner) > 100:
            self.errors.append("one_liner는 100자 이하여야 합니다.")

    def _validate_problem(self, problem: Optional[Dict]) -> None:
        """문제 정의 검증"""
        if not problem:
            return

        if "user_pain" not in problem or not problem["user_pain"]:
            self.errors.append("problem.user_pain이 필요합니다. (최소 2개)")
        elif len(problem["user_pain"]) < 2:
            self.errors.append("problem.user_pain은 최소 2개 이상이어야 합니다.")

        if "existing_alternatives_limit" not in problem or not problem["existing_alternatives_limit"]:
            self.errors.append("problem.existing_alternatives_limit이 필요합니다.")

    def _validate_target(self, target: Optional[Dict]) -> None:
        """타깃 사용자 검증"""
        if not target:
            return

        if "primary" not in target or not target["primary"]:
            self.errors.append("target.primary가 필요합니다.")
            return

        primary = target["primary"]
        required = ["age", "job", "context", "pain_point"]

        for field in required:
            if field not in primary or not primary[field]:
                self.errors.append(f"target.primary.{field}가 필요합니다.")

        if "motivation" not in target or not target["motivation"]:
            self.errors.append("target.motivation이 필요합니다.")

    def _validate_features(self, features: Optional[Dict]) -> None:
        """기능 검증"""
        if not features:
            return

        if "must_have" not in features or not features["must_have"]:
            self.errors.append("features.must_have가 필요합니다. (최소 3개)")
        elif len(features["must_have"]) < 3:
            self.errors.append("features.must_have는 최소 3개 이상이어야 합니다.")
        else:
            for i, feature in enumerate(features["must_have"]):
                if "name" not in feature or not feature["name"]:
                    self.errors.append(f"features.must_have[{i}].name이 필요합니다.")
                if "description" not in feature or not feature["description"]:
                    self.errors.append(f"features.must_have[{i}].description이 필요합니다.")

    def _validate_constraints(self, constraints: Optional[Dict]) -> None:
        """제약사항 검증"""
        if not constraints:
            return

        required = ["platform", "budget", "timeline"]

        for field in required:
            if field not in constraints or not constraints[field]:
                self.errors.append(f"constraints.{field}가 필요합니다.")


def validate_user_input(user_input: Dict[str, Any]) -> bool:
    """
    사용자 입력 검증 (헬퍼 함수)

    Args:
        user_input: YAML에서 로드된 사용자 입력

    Returns:
        검증 성공 여부

    Raises:
        ValidationError: 검증 실패 시
    """
    validator = InputValidator()
    return validator.validate(user_input)
