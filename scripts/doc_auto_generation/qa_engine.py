"""
QA 자문자답 엔진 (Ver02)

각 문서 생성 후 품질 검증을 위한 질문-답변 반복
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import TYPE_CHECKING, List, Optional

if TYPE_CHECKING:
    from .llm_providers import LLMProvider


@dataclass
class QAQuestion:
    """QA 질문 정의"""

    question: str
    context: str
    priority: int  # 1=높음, 2=중간, 3=낮음


@dataclass
class QAResult:
    """QA 결과"""

    question: str
    answer: str
    improved_content: Optional[str]
    iteration: int


class QAEngine:
    """자문자답 검증 엔진"""

    def __init__(
        self, llm_provider: LLMProvider, max_iterations: int = 2, improvement_threshold: float = 0.1
    ):
        """
        Args:
            llm_provider: LLM Provider 인스턴스
            max_iterations: 최대 반복 횟수
            improvement_threshold: 개선 임계값 (0.0 ~ 1.0)
        """
        self.llm = llm_provider
        self.max_iterations = max_iterations
        self.improvement_threshold = improvement_threshold

    def run_qa_cycle(
        self, content: str, questions: List[QAQuestion], context: str, doc_type: str
    ) -> tuple[str, List[QAResult]]:
        """
        QA 사이클 실행

        Args:
            content: 현재 문서 내용
            questions: 검증 질문 목록
            context: 이전 문서 컨텍스트
            doc_type: 문서 타입

        Returns:
            (개선된 내용, QA 결과 목록)
        """
        results: List[QAResult] = []
        current_content = content

        for i in range(self.max_iterations):
            # 우선순위 높은 질문부터 선택
            selected_question = self._select_question(questions, i)
            if not selected_question:
                break

            # QA 실행
            qa_result = self._execute_qa(current_content, selected_question, context, doc_type, iteration=i)

            results.append(qa_result)

            # 개선된 내용이 있으면 반영
            if qa_result.improved_content:
                improvement_rate = self._calculate_improvement(current_content, qa_result.improved_content)

                if improvement_rate > self.improvement_threshold:
                    current_content = qa_result.improved_content
                    print(f"    [QA {i+1}] 개선율: {improvement_rate:.1%}")

        return current_content, results

    def _select_question(self, questions: List[QAQuestion], iteration: int) -> Optional[QAQuestion]:
        """
        반복 회차에 맞는 질문 선택

        Args:
            questions: 질문 목록
            iteration: 현재 반복 회차

        Returns:
            선택된 질문 (없으면 None)
        """
        if iteration >= len(questions):
            return None

        # 우선순위 정렬 후 순서대로 선택
        sorted_questions = sorted(questions, key=lambda q: q.priority)
        return sorted_questions[iteration]

    def _execute_qa(
        self, content: str, question: QAQuestion, context: str, doc_type: str, iteration: int
    ) -> QAResult:
        """
        단일 QA 실행

        Args:
            content: 현재 문서 내용
            question: 질문
            context: 컨텍스트
            doc_type: 문서 타입
            iteration: 반복 회차

        Returns:
            QA 결과
        """
        prompt = f"""당신은 {doc_type} 문서 작성 전문가입니다.

## 컨텍스트
{context}

## 현재 문서
{content}

## 검토 질문
{question.question}

위 질문에 대해 답변하고, 필요하다면 문서를 개선해 주세요.

반드시 아래 형식으로 응답하세요:

[답변]
(질문에 대한 구체적인 답변)

[개선된 문서]
(개선이 필요한 경우 전체 문서 출력, 필요 없으면 "개선 불필요")
"""

        try:
            response = self.llm.generate(prompt, system="PRD 작성 전문가로서 구체적이고 실용적인 답변을 제공합니다.")

            # 응답 파싱
            if "[개선된 문서]" in response and "개선 불필요" not in response:
                parts = response.split("[개선된 문서]")
                answer = parts[0].replace("[답변]", "").strip()
                improved = parts[1].strip()
                return QAResult(
                    question=question.question, answer=answer, improved_content=improved, iteration=iteration
                )
            else:
                answer = response.replace("[답변]", "").strip()
                return QAResult(
                    question=question.question, answer=answer, improved_content=None, iteration=iteration
                )

        except Exception as e:
            print(f"    [경고] QA 실행 중 에러: {e}")
            return QAResult(
                question=question.question, answer=f"에러 발생: {e}", improved_content=None, iteration=iteration
            )

    def _calculate_improvement(self, original: str, improved: str) -> float:
        """
        개선 정도 계산

        Args:
            original: 원본 문서
            improved: 개선된 문서

        Returns:
            개선율 (0.0 ~ 1.0)
        """
        # 길이 변화
        len_original = len(original)
        len_improved = len(improved)

        if len_original == 0:
            return 1.0

        # 길이 증가율 (최대 0.5 비중)
        length_score = min(abs(len_improved - len_original) / len_original, 0.5)

        # 유사도 (최대 0.5 비중)
        similarity = SequenceMatcher(None, original, improved).ratio()
        similarity_score = (1.0 - similarity) * 0.5

        return length_score + similarity_score

    def finalize_content(self, content: str, doc_type: str) -> str:
        """
        최종 정제
        - 중복 제거
        - 포맷 정리
        - TODO/가설 표시

        Args:
            content: 문서 내용
            doc_type: 문서 타입

        Returns:
            정제된 문서
        """
        # 1. 중복 단락 제거
        content = self._deduplicate_paragraphs(content, threshold=0.85)

        # 2. 플레이스홀더 검증
        content = self._validate_placeholders(content)

        # 3. 포맷 정리
        content = self._normalize_format(content)

        return content

    def _deduplicate_paragraphs(self, text: str, threshold: float = 0.85) -> str:
        """
        중복 단락 제거

        Args:
            text: 텍스트
            threshold: 유사도 임계값

        Returns:
            중복 제거된 텍스트
        """
        paras = [p.strip() for p in text.split("\n\n")]
        seen: List[str] = []

        for para in paras:
            if not para:
                continue

            # 기존 단락과 유사도 체크
            is_duplicate = any(SequenceMatcher(None, para, prev).ratio() >= threshold for prev in seen)

            if not is_duplicate:
                seen.append(para)

        return "\n\n".join(seen) + ("\n" if text.endswith("\n") else "")

    def _validate_placeholders(self, text: str) -> str:
        """
        플레이스홀더 검증 및 경고

        Args:
            text: 텍스트

        Returns:
            원본 텍스트 (경고만 출력)
        """
        # 코드 블록 제외하고 플레이스홀더 찾기
        remaining = re.findall(r"\{[가-힣a-zA-Z_\s]+\}", text)
        code_blocks = re.findall(r"```[\s\S]*?```", text)

        actual: List[str] = []
        for ph in remaining:
            if not any(ph in block for block in code_blocks):
                actual.append(ph)

        if actual:
            print(f"    [경고] 남은 플레이스홀더: {actual}")

        return text

    def _normalize_format(self, text: str) -> str:
        """
        포맷 정리

        Args:
            text: 텍스트

        Returns:
            정리된 텍스트
        """
        # 연속된 빈 줄 제거 (최대 2개까지)
        text = re.sub(r"\n{3,}", "\n\n", text)

        # 마크다운 헤딩 앞뒤 공백 정리
        text = re.sub(r"\n+(#{1,6}\s)", r"\n\n\1", text)

        # 리스트 앞뒤 공백 정리
        text = re.sub(r"\n+([-*]\s)", r"\n\1", text)

        return text.strip() + "\n"
