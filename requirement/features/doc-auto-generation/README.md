# doc-auto-generation 문서 현황

* **기능명:** doc-auto-generation
* **한 줄 요약:** 여섯 개 필수 입력만으로 템플릿 기반 전체 문서 세트를 자동 생성·검증
* **상태:** draft
* **최근 업데이트:** 2025-12-02

## 문서 리스트

- planning/FEATURE_REQUEST.md (초기 입력)
- planning/PRD.md
- planning/IA.md
- planning/UserFlow.md
- design/Wireframe_REQ.md
- design/Storyboard_REQ.md
- development/SDD.md
- development/API.md
- qa/TDD.md

## 실행/검증 절차

1. `scripts/doc_auto_generation/generate_docs.py`로 필수 입력(6항목)과 옵션(`dedup_threshold` 기본 0.82, `template_root`)을 받아 문서 생성 실행
2. `scripts/doc_auto_generation/test_runner.py` 또는 `pytest tests/doc_auto_generation/`으로 파이프라인 단위/통합 테스트 수행
3. `GET /api/v1/doc-generation/requests/{id}`로 실행 상태/리포트 확인 후 `GET /requests/{id}/artifacts`로 산출물 검증

## 참고

* 템플릿 출처: `requirement/templates/`
* 작업 규칙: `AI_CONTEXT.md`, `AI_Playbook.md`
