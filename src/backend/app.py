from __future__ import annotations

import importlib
from pathlib import Path
from typing import List

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

DEV_ROOT = Path(__file__).resolve().parents[1] / "web" / "dev"
FEATURES_ROOT = Path(__file__).resolve().parent / "features"


def discover_feature_routers() -> List[str]:
    routers = []
    if not FEATURES_ROOT.exists():
        return routers
    for sub in FEATURES_ROOT.iterdir():
        if not sub.is_dir():
            continue
        if "-" in sub.name:
            continue  # invalid module name, skip
        if (sub / "routes.py").exists():
            module_path = f"src.backend.features.{sub.name}.routes"
            routers.append(module_path)
    return routers


def create_app() -> FastAPI:
    app = FastAPI(title="ATO Dev App", version="0.1.0")

    for module_path in discover_feature_routers():
        module = importlib.import_module(module_path)
        router = getattr(module, "router", None)
        if router:
            app.include_router(router)

    if DEV_ROOT.exists():
        app.mount("/dev", StaticFiles(directory=str(DEV_ROOT)), name="dev")

    @app.get("/", response_class=HTMLResponse)
    def dev_index() -> str:
        index_path = DEV_ROOT / "index.html"
        if index_path.exists():
            return index_path.read_text(encoding="utf-8")
        return "<h1>Dev UI not found</h1>"

    return app
