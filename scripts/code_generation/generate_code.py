"""
Generate FastAPI skeleton (routes, schemas, tests) and dev UI for a feature.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict

BACKEND_ROOT = Path("src/backend/features")
WEB_ROOT = Path("src/web/dev")
TEST_ROOT = Path("tests/backend/features")


ROUTES_TEMPLATE = """from __future__ import annotations

from fastapi import APIRouter, HTTPException
from .schemas import RequestModel, ResponseModel

router = APIRouter(prefix="/api/{feature_name}", tags=["{feature_name}"])


@router.post("/execute", response_model=ResponseModel)
async def execute(payload: RequestModel) -> ResponseModel:
    # TODO: 실제 비즈니스 로직 구현 (현재는 에코/예시)
    if hasattr(payload, "a") and hasattr(payload, "b") and hasattr(payload, "op"):
        if payload.op == "add":
            result = payload.a + payload.b
        elif payload.op == "sub":
            result = payload.a - payload.b
        else:
            raise HTTPException(status_code=400, detail="지원하지 않는 연산")
        return ResponseModel(result=result)
    return ResponseModel(message="ok")
"""


SCHEMAS_TEMPLATE = """from __future__ import annotations

from pydantic import BaseModel, field_validator


class RequestModel(BaseModel):
    a: float | None = None
    b: float | None = None
    op: str | None = None

    @field_validator("op")
    @classmethod
    def validate_op(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if v not in {"add", "sub"}:
            raise ValueError("op must be 'add' or 'sub'")
        return v


class ResponseModel(BaseModel):
    result: float | None = None
    message: str | None = None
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
    resp = client.post("/api/{feature_slug}/execute", json={{"a": 2, "b": 3, "op": "add"}})
    assert resp.status_code == 200


def test_{feature_slug}_error_path():
    app = create_app()
    client = TestClient(app)
    resp = client.post("/api/{feature_slug}/execute", json={{"a": 1, "op": "mul"}})
    assert resp.status_code in (400, 422)
"""


HTML_TEMPLATE = """<!doctype html>
<html lang=\"ko\">
<head>
  <meta charset=\"UTF-8\" />
  <title>{feature_name} Demo</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background:#f6f8fa; margin:0; padding:24px; }}
    h1 {{ margin-bottom:12px; }}
    label {{ display:block; margin:8px 0 4px; font-weight:600; }}
    input, textarea {{ width:100%; padding:10px; font-size:16px; border:1px solid #d0d7de; border-radius:8px; }}
    button {{ margin-top:12px; padding:10px 16px; font-size:16px; border:none; border-radius:8px; background:#0f62fe; color:white; cursor:pointer; }}
    pre {{ background:#0b1021; color:#e6edf3; padding:12px; border-radius:8px; overflow:auto; }}
    .error {{ color:#d32f2f; margin-top:8px; }}
  </style>
</head>
<body>
  <h1>{feature_name} API Demo</h1>
  <p>{one_liner}</p>
  <label for=\"inputA\">숫자 A</label>
  <input id=\"inputA\" type=\"number\" value=\"3\" />
  <label for=\"inputB\">숫자 B</label>
  <input id=\"inputB\" type=\"number\" value=\"4\" />
  <div style=\"margin-top:8px;\">
    <button onclick=\"run('add')\">+ 더하기</button>
    <button onclick=\"run('sub')\" style=\"margin-left:8px; background:#d0d7de; color:#111;\">- 빼기</button>
  </div>
  <div id=\"error\" class=\"error\"></div>
  <h3>결과</h3>
  <pre id=\"output\">(응답이 여기 표시됩니다)</pre>
  <p><a href=\"/dev/index.html\">← 목록으로</a></p>
  <script src=\"index.js\"></script>
</body>
</html>
"""


JS_TEMPLATE = """async function run(op) {
  const a = Number(document.getElementById('inputA').value);
  const b = Number(document.getElementById('inputB').value);
  const output = document.getElementById('output');
  const errorEl = document.getElementById('error');
  errorEl.textContent = '';
  output.textContent = '요청 중...';
  try {
    const res = await fetch('/api/{feature_slug}/execute', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ a, b, op }),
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


def ensure_dirs(slug: str) -> Dict[str, Path]:
    backend_dir = BACKEND_ROOT / slug
    web_dir = WEB_ROOT / slug.replace("_", "-")
    test_dir = TEST_ROOT / slug
    backend_dir.mkdir(parents=True, exist_ok=True)
    web_dir.mkdir(parents=True, exist_ok=True)
    test_dir.mkdir(parents=True, exist_ok=True)
    return {
        "backend": backend_dir,
        "web": web_dir,
        "test": test_dir,
    }


def generate(feature: str, one_liner: str) -> None:
    slug = feature.replace("-", "_")
    dirs = ensure_dirs(slug)

    (dirs["backend"] / "__init__.py").write_text("# feature package\n", encoding="utf-8")
    (dirs["backend"] / "schemas.py").write_text(SCHEMAS_TEMPLATE, encoding="utf-8")
    (dirs["backend"] / "routes.py").write_text(ROUTES_TEMPLATE.format(feature_name=slug), encoding="utf-8")

    (dirs["test"] / f"test_{slug}.py").write_text(TEST_TEMPLATE.format(feature_name=feature, feature_slug=slug), encoding="utf-8")

    (dirs["web"] / "index.html").write_text(
        HTML_TEMPLATE.replace("{feature_name}", feature).replace("{one_liner}", one_liner),
        encoding="utf-8",
    )
    (dirs["web"] / "index.js").write_text(
        JS_TEMPLATE.replace("{feature_slug}", slug),
        encoding="utf-8",
    )

    dev_index = WEB_ROOT / "index.html"
    dev_index.parent.mkdir(parents=True, exist_ok=True)
    links = []
    for sub in sorted(p.name for p in WEB_ROOT.iterdir() if p.is_dir()):
        links.append(f'<li><a href="/dev/{sub}/index.html">{sub}</a></li>')
    dev_index.write_text(
        """<!doctype html>
<html lang=\"ko\">
<head><meta charset=\"UTF-8\"><title>Dev Features</title></head>
<body><h1>Dev Feature Demos</h1><ul>{links}</ul></body>
</html>
""".replace("{links}", "".join(links)),
        encoding="utf-8",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate FastAPI skeleton + dev UI")
    parser.add_argument("feature_name")
    parser.add_argument("--one-liner", required=True, help="한 줄 요약")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    generate(args.feature_name, args.one_liner)
    print(f"[ok] generated skeleton for {args.feature_name}")


if __name__ == "__main__":
    main()
