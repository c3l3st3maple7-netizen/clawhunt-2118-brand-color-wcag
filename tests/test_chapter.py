"""Chapter generation: coverage of the acceptance criteria and self-consistency."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from brand.revisions import CHANGES, DEVIATIONS
from brand.system import ALL_TOKENS, BY_NAME
from colorlab.chapter import build_chapter, build_revision_diff, measure
from colorlab.matrix import build_matrix
from colorlab.wcag import contrast_ratio

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def chapter(cells, cat_checks, seq_checks) -> str:
    return build_chapter(build_matrix(), cat_checks, seq_checks)


def test_chapter_is_long_enough_to_be_a_brand_chapter(chapter: str) -> None:
    assert len(chapter) > 12_000


def test_chapter_has_the_required_sections(chapter: str) -> None:
    for heading in (
        "## 1. 适用范围与本次修订摘要",
        "## 3. 基础色",
        "## 5. 对比度矩阵",
        "## 6. 深色背景用色规则",
        "## 7. 数据可视化配色",
        "## 8. 修订前后对照表",
        "## 10. 复现方式",
    ):
        assert heading in chapter, heading


def test_every_change_and_deviation_appears(chapter: str) -> None:
    for change in CHANGES:
        for deviation_id in change.deviations:
            assert deviation_id in chapter
    for record in DEVIATIONS:
        assert record.id in chapter


def test_every_token_is_documented(chapter: str) -> None:
    # Palette tables and the matrix must name all 89 tokens somewhere.
    missing = [t.name for t in ALL_TOKENS if t.name not in chapter]
    assert not missing, missing[:5]


def test_matrix_table_has_one_row_per_text_token(chapter: str) -> None:
    rows = [line for line in chapter.splitlines() if line.startswith("| `text.") or line.startswith("| `functional.")]
    assert len(rows) >= 13


def test_matrix_numbers_match_the_measurement(chapter: str) -> None:
    # A spot check straight out of the printed table.
    expected = contrast_ratio(BY_NAME["color.text.secondary"].value, BY_NAME["color.surface.muted"].value)
    assert f"{int(expected * 100) / 100:.2f}" in chapter


def test_chapter_prints_ratios_with_the_documented_downward_rounding(chapter: str) -> None:
    # 7.617674... must be printed 7.61 (floor), never 7.62 (half-up); the old
    # generator mixed the two rules between section 3 and the matrix.
    from colorlab.wcag import format_ratio

    value = format_ratio(contrast_ratio("#FFFFFF", "#12539E"))
    assert value == "7.61:1"
    assert value in chapter
    assert "7.62:1" not in chapter


def test_chapter_does_not_claim_a_fake_style_dictionary_prefix(chapter: str) -> None:
    assert "--color-brand-primary" in chapter
    assert "--color-color-" not in chapter
    assert "再加一层 color 前缀" not in chapter


def test_rule_sentences_are_present(chapter: str) -> None:
    assert "正文 ≥ 24px" in chapter
    assert "不得循环复用颜色" in chapter
    assert "不使用纯黑" in chapter


def test_revision_rows_show_before_and_after(chapter: str) -> None:
    for change in CHANGES:
        assert change.before in chapter or change.before.split(" ")[-1] in chapter
        assert change.after in chapter or change.after.split(" ")[-1] in chapter


def test_measure_is_a_rendered_figure(cat_checks) -> None:
    for change in CHANGES:
        value = measure(change, cat_checks[0].worst)
        assert value
        if change.metric == "contrast" and change.measure_bg:
            assert ":1" in value


def test_chapter_is_deterministic(cells, cat_checks, seq_checks) -> None:
    first = build_chapter(cells, cat_checks, seq_checks)
    second = build_chapter(cells, cat_checks, seq_checks)
    assert first == second


def test_committed_chapter_matches_the_generator(cells, cat_checks, seq_checks) -> None:
    path = ROOT / "docs" / "color-chapter.md"
    assert path.exists(), "run scripts/build_all.py"
    assert path.read_text(encoding="utf-8") == build_chapter(cells, cat_checks, seq_checks)


def test_revision_diff_document_has_one_section_per_change(cat_checks) -> None:
    text = build_revision_diff(cat_checks[0].worst)
    for change in CHANGES:
        assert f"## {change.n}. {change.title}" in text


def test_committed_revision_diff_matches_the_generator(cat_checks) -> None:
    path = ROOT / "docs" / "revision-diff.md"
    assert path.exists(), "run scripts/build_all.py"
    assert path.read_text(encoding="utf-8") == build_revision_diff(cat_checks[0].worst)


def test_matrix_csv_is_complete() -> None:
    path = ROOT / "out" / "contrast-matrix.csv"
    assert path.exists(), "run scripts/build_all.py"
    lines = path.read_text(encoding="utf-8").splitlines()
    from brand.system import BACKGROUND_ROLES, TEXT_ROLES

    assert len(lines) == 1 + len(TEXT_ROLES) * len(BACKGROUND_ROLES)
    assert lines[0].startswith("text_token")


def test_cvd_csv_records_every_adjacent_pair() -> None:
    path = ROOT / "out" / "cvd-checks.csv"
    assert path.exists(), "run scripts/build_all.py"
    rows = path.read_text(encoding="utf-8").splitlines()
    assert len(rows) >= 1 + 11 * 2 + 6 * 2


def test_chapter_figures_are_referenced_and_exist(chapter: str) -> None:
    links = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", chapter)
    assert links
    for link in links:
        path = (ROOT / "docs" / link).resolve()
        assert path.exists(), link
        assert path.stat().st_size > 4_000, link


def test_delivered_test_results_have_no_machine_paths() -> None:
    path = ROOT / "docs" / "test-results.txt"
    if not path.exists():
        pytest.skip("run scripts/test.sh")
    body = path.read_text(encoding="utf-8")
    for marker in ("/workspace/", "site-packages", "hostedtoolcache", "/home/runner"):
        assert marker not in body, marker


def test_token_json_is_valid_json_with_a_schema_key() -> None:
    document = json.loads((ROOT / "tokens" / "color.tokens.json").read_text(encoding="utf-8"))
    assert "$schema" in document
    assert "color" in document
