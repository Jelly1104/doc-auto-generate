from pathlib import Path
import sys

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.backend.app import create_app  # noqa: E402


def test_doc_auto_generation_happy_path():
    app = create_app()
    client = TestClient(app)
    payload = {
        "feature_name": "doc-auto-generation",
        "summary": "템플릿 기반 문서 자동 생성",
        "background": "최소 입력으로 9종 문서 자동화",
        "target_user": "AI PX",
        "scenarios": "단일 요청으로 PRD~TDD 생성",
        "success_criteria": "1회 요청으로 모든 문서 생성",
    }
    resp = client.post("/api/doc_auto_generation/execute", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "result" in data
    assert len(data["result"]) == 9


def test_doc_auto_generation_error_path():
    app = create_app()
    client = TestClient(app)
    payload = {"feature_name": "", "summary": "", "background": "", "target_user": "", "scenarios": "", "success_criteria": ""}
    resp = client.post("/api/doc_auto_generation/execute", json=payload)
    assert resp.status_code in (400, 422)
