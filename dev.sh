#!/bin/bash

# Doc Generator v0.3 - 로컬 개발 서버 시작

set -e

# 색상 정의
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "=========================================="
echo "Doc Generator v0.3 - 로컬 개발 서버"
echo "=========================================="
echo ""

# 함수: 서버 시작
start_backend() {
    echo -e "${BLUE}🚀 FastAPI 백엔드 시작 중...${NC}"
    echo "   주소: http://localhost:8000"
    echo "   문서: http://localhost:8000/docs"
    echo ""
    python -m uvicorn scripts.doc_auto_generation.server_v03:app \
        --reload \
        --host 127.0.0.1 \
        --port 8000
}

start_frontend() {
    echo -e "${BLUE}🚀 Next.js 프론트엔드 시작 중...${NC}"
    echo "   주소: http://localhost:3000"
    echo ""
    cd src/web
    npm run dev
}

# 사용 안내
echo -e "${YELLOW}두 개의 터미널 탭을 열어서 다음을 실행하세요:${NC}"
echo ""
echo "터미널 1 (백엔드):"
echo -e "  ${GREEN}./dev-backend.sh${NC}"
echo ""
echo "터미널 2 (프론트엔드):"
echo -e "  ${GREEN}./dev-frontend.sh${NC}"
echo ""
echo "또는 단일 명령어로 실행:"
echo ""
echo -e "${YELLOW}백엔드만:${NC}"
echo -e "  ${GREEN}python -m uvicorn scripts.doc_auto_generation.server_v03:app --reload${NC}"
echo ""
echo -e "${YELLOW}프론트엔드만:${NC}"
echo -e "  ${GREEN}cd src/web && npm run dev${NC}"
echo ""
echo "=========================================="
echo ""

# 인수 처리
case "${1:-}" in
    "backend")
        start_backend
        ;;
    "frontend")
        start_frontend
        ;;
    "all")
        echo -e "${RED}이 스크립트는 단일 서버만 실행합니다.${NC}"
        echo "여러 터미널에서 백엔드와 프론트엔드를 분리하여 실행해주세요."
        exit 1
        ;;
    *)
        echo -e "${RED}사용법: $0 [backend|frontend]${NC}"
        exit 1
        ;;
esac
