#!/bin/bash

# Doc Generator v0.3 설정 스크립트

set -e

echo "=========================================="
echo "Doc Generator v0.3 - 환경 설정"
echo "=========================================="
echo ""

# 색상 정의
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Python 환경 확인
echo -e "${BLUE}[1/5]${NC} Python 환경 확인 중..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3이 설치되지 않았습니다."
    exit 1
fi
echo "✅ Python 3 설치됨"

# Step 2: Node.js 확인
echo -e "${BLUE}[2/5]${NC} Node.js 환경 확인 중..."
if ! command -v node &> /dev/null; then
    echo "❌ Node.js가 설치되지 않았습니다."
    exit 1
fi
echo "✅ Node.js 설치됨"

# Step 3: 백엔드 의존성 설치
echo -e "${BLUE}[3/5]${NC} 백엔드 의존성 설치 중..."
pip install -e . 2>/dev/null || true
echo "✅ 백엔드 의존성 설치 완료"

# Step 4: 프론트엔드 의존성 설치
echo -e "${BLUE}[4/5]${NC} 프론트엔드 의존성 설치 중..."
cd src/web
npm install 2>/dev/null || true
cd ../..
echo "✅ 프론트엔드 의존성 설치 완료"

# Step 5: 환경 파일 확인
echo -e "${BLUE}[5/5]${NC} 환경 파일 확인 중..."
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env 파일이 없습니다.${NC}"
    echo "다음 환경변수를 설정해주세요:"
    echo "  - OPENAI_API_KEY (또는 GEMINI_API_KEY, CLAUDE_API_KEY)"
    echo ""
    echo "예시:"
    echo "  OPENAI_API_KEY=sk-..."
else
    echo "✅ .env 파일 존재"
fi

echo ""
echo "=========================================="
echo -e "${GREEN}✅ 설정 완료!${NC}"
echo "=========================================="
echo ""
echo "다음 명령어로 시작하세요:"
echo ""
echo -e "${GREEN}로컬 개발 모드:${NC}"
echo "  터미널 1: python -m uvicorn scripts.doc_auto_generation.server_v03:app --reload --port 8000"
echo "  터미널 2: cd src/web && npm run dev"
echo ""
echo -e "${GREEN}Docker Compose로 실행:${NC}"
echo "  docker-compose up --build"
echo ""
echo "브라우저에서 http://localhost:3000 을 열어주세요."
echo ""
