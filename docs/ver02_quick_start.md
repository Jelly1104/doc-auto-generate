# Ver02 빠른 시작 가이드

5분 안에 Ver02를 시작하는 방법

## 1단계: 환경 설정 (1분)

```bash
# 1. API 키 설정
echo 'GEMINI_API_KEY=your_api_key_here' >> .env

# 2. 패키지 설치
pip install google-generativeai pyyaml
```

## 2단계: 샘플 실행 (2분)

```bash
# 제공된 샘플로 테스트
python -m scripts.doc_auto_generation.generate_docs_v2 \
  --yaml requirement/user_inputs/sample_fitness_app.yaml \
  --provider gemini \
  --qa-iterations 1
```

결과:
- `requirement/features/FitLunch/` 폴더에 9종 문서 생성
- 약 2~3분 소요

## 3단계: 내 프로젝트로 시작 (2분)

```bash
# 1. 템플릿 복사
cp requirement/templates/USER_INPUT_TEMPLATE.yaml \
   requirement/user_inputs/my_project.yaml

# 2. 편집 (필수 항목만)
vim requirement/user_inputs/my_project.yaml
```

최소 입력 항목:
- `app_name`: 앱 이름
- `one_liner`: 한 줄 설명
- `problem.user_pain`: 사용자 불편 3개
- `target.primary`: 타깃 사용자 정보
- `features.must_have`: 필수 기능 3개
- `constraints`: 플랫폼, 예산, 일정

```bash
# 3. 생성
python -m scripts.doc_auto_generation.generate_docs_v2 \
  --yaml requirement/user_inputs/my_project.yaml \
  --provider gemini
```

## 완료!

생성된 문서 확인:
```bash
ls -la requirement/features/[앱이름]/
```

---

## 다음 단계

- [상세 사용법](./ver02_usage_guide.md)
- [Ver01과 비교](./ver02_migration_guide.md)
- [API 사용](./ver02_usage_guide.md#api-사용법)

## 문제 해결

**API 키 에러?**
```bash
# Gemini API 키 발급
# https://makersuite.google.com/app/apikey
```

**너무 느림?**
```bash
# QA 줄이기
--qa-iterations 1
```

**비용 절감?**
```bash
# 4단계 모드
--mode optimized
```
