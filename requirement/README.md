# requirement/ 폴더 가이드

이 폴더는 기능별 기획·설계·QA 문서를 관리한다. 코드 변경 시 관련 문서를 즉시 동기화한다.

---

## 1. 폴더 구조

```
requirement/
├── README.md
├── templates/                    # 문서 템플릿 모음
└── features/{기능명}/            # 기능별 문서
    ├── README.md                 # 문서 현황 요약
    ├── planning/                # FEATURE_REQUEST, PRD, IA, UserFlow
    ├── design/                  # Wireframe 요구사항, Storyboard 요구사항
    ├── development/             # SDD, API 명세
    └── qa/                      # TDD
```

---

## 2. 문서 생성 체인

사용자 최초 입력 `FEATURE_REQUEST.md`를 시작으로 아래 순서로 문서를 생성한다. 각 단계는 `templates/`의 대응 템플릿을 따른다.

1) PRD ← planning/FEATURE_REQUEST.md  
2) IA, UserFlow ← planning/PRD.md  
3) Wireframe 요구사항 ← IA.md, UserFlow.md  
4) Storyboard 요구사항 ← Wireframe_REQ.md  
5) SDD ← PRD.md, Storyboard_REQ.md  
6) API 명세 ← SDD.md  
7) TDD ← PRD.md, SDD.md

---

## 3. 작성 규칙

* 파일명은 영문 스네이크 케이스(`doc-auto-generation` 등)로 작성한다.
* 템플릿의 메타데이터(`status`, `created`, `updated`, `author`, `source`)를 채워 넣는다.
* 문서와 코드가 변경되면 서로 참조 경로를 명시한다.
* 폐기 시에는 바로 삭제하지 말고 상태를 `deprecated`로 변경 후 `archive/`로 이동한다(필요 시 생성).

---

## 4. 작업 흐름 체크리스트

- [ ] `features/{기능명}` 폴더 생성
- [ ] `planning/FEATURE_REQUEST.md` 작성
- [ ] PRD → IA → UserFlow → Wireframe_REQ → Storyboard_REQ → SDD → API → TDD 순서로 작성
- [ ] 코드 구현과 테스트 작성 시 관련 문서 업데이트
