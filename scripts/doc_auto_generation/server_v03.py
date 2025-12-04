"""
Ver03 메인 서버 (FastAPI + Web UI)
"""
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .api_v03 import create_app

load_dotenv()

# 경로 설정
REPO_ROOT = Path(__file__).parent.parent.parent
TEMPLATE_ROOT = REPO_ROOT / "requirement" / "templates"
OUTPUT_ROOT = REPO_ROOT / "requirement" / "features"
STATIC_DIR = REPO_ROOT / "src" / "web" / "out"  # Next.js 빌드 출력

# FastAPI 앱 생성
app = create_app(TEMPLATE_ROOT, OUTPUT_ROOT)

# CORS 설정 (개발/프로덕션 모두 지원)
allowed_origins = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8000",
    "https://pictures-tions-scale-met.trycloudflare.com",
    "https://normally-impulsive-myah.ngrok-free.dev",
]

# 환경 변수에서 추가 오리진 받기
if os.getenv("ALLOWED_ORIGINS"):
    allowed_origins.extend(os.getenv("ALLOWED_ORIGINS", "").split(","))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("API_PORT", 8000))
    host = os.getenv("API_HOST", "0.0.0.0")
    reload = os.getenv("ENV", "development") == "development"
    
    uvicorn.run(
        "scripts.doc_auto_generation.server_v03:app",
        host=host,
        port=port,
        reload=reload,
    )
