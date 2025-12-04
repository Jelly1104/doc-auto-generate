import os
from pathlib import Path
import sys
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.backend.app import create_app  # noqa: E402


def test_doc_auto_generation_status_ok():
    client = TestClient(create_app())
    os.environ["OPENAI_API_KEY"] = ""  # LLM 비활성화 (빠른 상태 확인)
    payload = {
        "feature_name": "doc-auto-generation",
        "summary": "LLM 호출 상태 확인",
        "background": "자동 문서 생성",
        "target_user": "AI PX",
        "scenarios": "단일 요청으로 PRD~TDD 생성",
        "success_criteria": "1회 요청으로 모든 문서 생성",
    }
    resp = client.post("/api/doc_auto_generation/execute", json=payload)
    assert resp.status_code == 200
