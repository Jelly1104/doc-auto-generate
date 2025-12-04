from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.doc_auto_generation.generate_docs import (  # noqa: E402
    DEFAULT_DEDUP_THRESHOLD,
    GenerationInput,
    deduplicate_text,
    generate_documents,
)


def test_generate_documents_creates_all_files(tmp_path: Path) -> None:
    config = GenerationInput(
        feature_name="sample-feature",
        summary="요약",
        background="배경",
        target_user="사용자",
        scenarios="시나리오",
        success_criteria="성공 기준",
        template_root=Path("requirement/templates"),
        output_root=tmp_path,
        dedup_threshold=DEFAULT_DEDUP_THRESHOLD,
    )

    report = generate_documents(config)

    assert len(report["files"]) == 9
    for item in report["files"]:
        path = Path(item["path"])
        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert config.feature_name in content


def test_deduplicate_text_removes_similar_paragraphs() -> None:
    text = "문단1\n\n문단1 동일\n\n완전히 다른 문단"
    cleaned, duplicates = deduplicate_text(text, threshold=0.5)

    assert "문단1" in cleaned
    assert "완전히 다른 문단" in cleaned
    assert duplicates >= 1
