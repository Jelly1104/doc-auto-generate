"""
End-to-end generator:
1) 문서 9종 생성 (기존 generate_docs 엔진)
2) FastAPI 스켈레톤(routes, schemas, tests) 생성
3) Dev 데모 UI 생성 및 /dev 목록 갱신
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.doc_auto_generation.generate_docs import GenerationInput, generate_documents

BACKEND_ROOT = Path("src/backend/features")
WEB_ROOT = Path("src/web/dev")
TEST_ROOT = Path("tests/backend/features")


ROUTES_TEMPLATE = """from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .schemas import DocgenRequest, DocgenResponse

router = APIRouter(prefix="/api/{feature_slug}", tags=["{feature_slug}"])


@router.post("/execute", response_model=DocgenResponse)
async def execute(payload: DocgenRequest) -> DocgenResponse:
    if payload.data is None:
        raise HTTPException(status_code=400, detail="data 필수")
    return DocgenResponse(result=payload.data)
"""


SCHEMAS_TEMPLATE = """from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel


class DocgenRequest(BaseModel):
    data: Optional[Dict[str, Any]] = None


class DocgenResponse(BaseModel):
    result: Optional[Dict[str, Any]] = None
"""


TEST_TEMPLATE = """from pathlib import Path
import sys

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.backend.app import create_app  # noqa: E402


def test_{feature_slug}_happy_path():
    app = create_app()
    client = TestClient(app)
    resp = client.post("/api/{feature_slug}/execute", json={"data": {"foo": "bar"}})
    assert resp.status_code == 200
    assert resp.json()["result"]["foo"] == "bar"


def test_{feature_slug}_error_path():
    app = create_app()
    client = TestClient(app)
    resp = client.post("/api/{feature_slug}/execute", json={})
    assert resp.status_code in (400, 422)
"""


HTML_TEMPLATE = """<!doctype html>
<html lang=\"ko\">
<head>
  <meta charset=\"UTF-8\" />
  <title>{{FEATURE_NAME}} Demo</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, \"Segoe UI\", sans-serif; background:#f6f8fa; margin:0; padding:24px; }}
    h1 {{ margin-bottom:12px; }}
    textarea {{ width:100%; height:140px; padding:10px; font-size:14px; border:1px solid #d0d7de; border-radius:8px; }}
    button {{ margin-top:12px; padding:10px 16px; font-size:16px; border:none; border-radius:8px; background:#0f62fe; color:white; cursor:pointer; }}
    pre {{ background:#0b1021; color:#e6edf3; padding:12px; border-radius:8px; overflow:auto; }}
    .error {{ color:#d32f2f; margin-top:8px; }}
  </style>
</head>
<body>
  <h1>{{FEATURE_NAME}} 문서/코드 데모</h1>
  <p>{{ONE_LINER}}</p>
  <label for=\"jsonInput\">요청 JSON</label>
  <textarea id=\"jsonInput\">{{\"data\": {\"foo\": \"bar\"}}}</textarea>
  <button onclick=\"run()\">실행하기</button>
  <div id=\"error\" class=\"error\"></div>
  <h3>응답</h3>
  <pre id=\"output\">(응답이 여기 표시됩니다)</pre>
  <p><a href=\"/dev/index.html\">← 목록으로</a></p>
  <script src=\"index.js\"></script>
</body>
</html>
"""


JS_TEMPLATE = """function safeParse(text) {
  try {
    return [JSON.parse(text), null];
  } catch (err) {
    return [null, err];
  }
}

async function run() {
  const raw = document.getElementById('jsonInput').value;
  const output = document.getElementById('output');
  const errorEl = document.getElementById('error');
  errorEl.textContent = '';
  const [payload, parseErr] = safeParse(raw);
  if (parseErr) {
    errorEl.textContent = '오류: JSON 파싱 실패';
    output.textContent = '';
    return;
  }
  output.textContent = '요청 중...';
  try {
    const res = await fetch('/api/{{FEATURE_SLUG}}/execute', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || '오류');
    output.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    output.textContent = '';
    errorEl.textContent = '오류: ' + (err?.message || '실패');
  }
}
"""


def slugify(name: str) -> str:
    return name.replace("-", "_")


def ensure_dirs(slug: str, feature_name: str) -> Dict[str, Path]:
    backend_dir = BACKEND_ROOT / slug
    web_dir = WEB_ROOT / feature_name
    test_dir = TEST_ROOT / slug
    backend_dir.mkdir(parents=True, exist_ok=True)
    web_dir.mkdir(parents=True, exist_ok=True)
    test_dir.mkdir(parents=True, exist_ok=True)
    return {"backend": backend_dir, "web": web_dir, "test": test_dir}


def update_dev_index() -> None:
    WEB_ROOT.mkdir(parents=True, exist_ok=True)
    links = []
    for sub in sorted(p.name for p in WEB_ROOT.iterdir() if p.is_dir()):
        links.append(f'<li><a href="/dev/{sub}/index.html">{sub}</a></li>')
    content = (
        "<!doctype html><html lang=\"ko\"><head><meta charset=\"UTF-8\"><title>Dev Features</title>"
        "</head><body><h1>Dev Feature Demos</h1><ul>{links}</ul></body></html>"
    ).replace("{links}", "".join(links) if links else "<li>등록된 데모가 없습니다.</li>")
    (WEB_ROOT / "index.html").write_text(content, encoding="utf-8")


def generate_code_and_ui(feature_name: str, one_liner: str) -> None:
    slug = slugify(feature_name)
    dirs = ensure_dirs(slug, feature_name)

    (dirs["backend"] / "__init__.py").write_text("# feature package\n", encoding="utf-8")
    (dirs["backend"] / "schemas.py").write_text(SCHEMAS_TEMPLATE, encoding="utf-8")
    routes_text = ROUTES_TEMPLATE.replace("{feature_slug}", slug).replace("{feature_name}", feature_name)
    (dirs["backend"] / "routes.py").write_text(routes_text, encoding="utf-8")

    test_text = TEST_TEMPLATE.replace("{feature_slug}", slug)
    (dirs["test"] / f"test_{slug}.py").write_text(test_text, encoding="utf-8")

    html_text = HTML_TEMPLATE.replace("{{FEATURE_NAME}}", feature_name).replace("{{ONE_LINER}}", one_liner)
    js_text = JS_TEMPLATE.replace("{{FEATURE_SLUG}}", slug)
    (dirs["web"] / "index.html").write_text(html_text, encoding="utf-8")
    (dirs["web"] / "index.js").write_text(js_text, encoding="utf-8")
    update_dev_index()


def run_generation(args: argparse.Namespace) -> Dict[str, Any]:
    doc_config = GenerationInput(
        feature_name=args.feature_name,
        summary=args.summary,
        background=args.background,
        target_user=args.target_user,
        scenarios=args.scenarios,
        success_criteria=args.success_criteria,
        author=args.author,
    )
    doc_report = generate_documents(doc_config)
    generate_code_and_ui(args.feature_name, args.summary)
    return {"docs": doc_report, "feature": args.feature_name}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate docs + FastAPI skeleton + dev UI")
    parser.add_argument("--feature-name", required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--background", required=True)
    parser.add_argument("--target-user", required=True)
    parser.add_argument("--scenarios", required=True)
    parser.add_argument("--success-criteria", required=True)
    parser.add_argument("--author", default="AI Agent")
    parser.add_argument("--json", action="store_true", help="print JSON report")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = run_generation(args)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"[ok] generated docs+code+ui for {args.feature_name}")


if __name__ == "__main__":
    main()
