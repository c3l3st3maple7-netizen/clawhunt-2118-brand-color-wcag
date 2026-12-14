"""The contrast matrix: coverage, verdicts and the never-allowed combinations."""

from __future__ import annotations

import pytest

from brand.system import BACKGROUND_ROLES, BY_NAME, TEXT_ROLES
from colorlab.matrix import (
    BODY_OK,
    FORBIDDEN,
    LARGE_ONLY,
    allowed_pairs_by_surface,
    forbidden_pairs,
    summary,
)
from colorlab.wcag import contrast_ratio, round_ratio


def test_matrix_covers_every_combination(cells) -> None:
    assert len(cells) == len(TEXT_ROLES) * len(BACKGROUND_ROLES)
    assert {(c.text, c.surface) for c in cells} == {(t, s) for t in TEXT_ROLES for s in BACKGROUND_ROLES}


def test_every_cell_carries_a_measured_ratio(cells) -> None:
    for cell in cells:
        expected = contrast_ratio(BY_NAME[cell.text].value, BY_NAME[cell.surface].value)
        assert cell.ratio == pytest.approx(expected), (cell.text, cell.surface)
        assert 1.0 <= cell.ratio <= 21.0


def test_verdict_follows_the_thresholds(cells) -> None:
    for cell in cells:
        if cell.semantic:
            assert cell.verdict == FORBIDDEN
            continue
        if cell.ratio >= 4.5:
            assert cell.verdict == BODY_OK
        elif cell.ratio >= 3.0:
            assert cell.verdict == LARGE_ONLY
        else:
            assert cell.verdict == FORBIDDEN


def test_white_on_primary_is_measured_and_passes(cells) -> None:
    cell = next(c for c in cells if c.text == "color.text.on-brand" and c.surface == "color.brand.primary")
    assert cell.verdict == BODY_OK
    assert round_ratio(cell.ratio) == round_ratio(contrast_ratio("#FFFFFF", "#12539E"))


def test_body_text_on_canvas_is_aaa(cells) -> None:
    cell = next(c for c in cells if c.text == "color.text.primary" and c.surface == "color.surface.canvas")
    assert cell.ratio >= 7.0


def test_secondary_text_clears_aa_on_every_light_surface(cells) -> None:
    light = [
        "color.surface.canvas",
        "color.surface.subtle",
        "color.surface.muted",
        "color.surface.brand-soft",
        "color.functional.success-soft",
        "color.functional.warning-soft",
        "color.functional.error-soft",
    ]
    for surface in light:
        cell = next(c for c in cells if c.text == "color.text.secondary" and c.surface == surface)
        assert cell.verdict == BODY_OK, surface


def test_tertiary_text_is_restricted_to_canvas(cells) -> None:
    allowed = [c.surface for c in cells if c.text == "color.text.tertiary" and c.verdict == BODY_OK]
    assert set(allowed) == {"color.surface.canvas"}


def test_disabled_text_is_never_allowed_for_body(cells) -> None:
    for cell in cells:
        if cell.text == "color.text.disabled":
            assert cell.verdict != BODY_OK, cell.surface


def test_error_text_on_success_background_is_banned_with_a_reason(cells) -> None:
    cell = next(
        c for c in cells if c.text == "color.functional.error" and c.surface == "color.functional.success-soft"
    )
    assert cell.verdict == FORBIDDEN
    assert cell.semantic
    assert "误读" in cell.reason


def test_on_brand_text_on_canvas_is_banned(cells) -> None:
    cell = next(c for c in cells if c.text == "color.text.on-brand" and c.surface == "color.surface.canvas")
    assert cell.verdict == FORBIDDEN and cell.semantic


def test_inverse_text_is_allowed_on_inverse_surfaces(cells) -> None:
    for text in ("color.text.inverse-primary", "color.text.inverse-secondary"):
        for surface in ("color.surface.inverse", "color.surface.inverse-raised"):
            cell = next(c for c in cells if c.text == text and c.surface == surface)
            assert cell.verdict in (BODY_OK, LARGE_ONLY), (text, surface)


def test_summary_adds_up(cells) -> None:
    stats = summary(cells)
    assert stats["total"] == len(cells)
    assert stats["body"] + stats["large_only"] + stats["forbidden"] == stats["total"]
    assert stats["forbidden_semantic"] >= 2


def test_every_surface_has_a_body_text_whitelist(cells) -> None:
    allowed = allowed_pairs_by_surface(cells)
    assert set(allowed) == set(BACKGROUND_ROLES)
    # Every surface the chapter uses must have at least one body-safe text colour.
    empty = [surface for surface, names in allowed.items() if not names]
    assert empty == [], empty


def test_surfaces_used_by_the_spec_are_all_matrix_columns() -> None:
    # Badge and brand backgrounds that the chapter tells designers to use must be
    # measured, not left outside the matrix.
    for surface in (
        "color.brand.primary",
        "color.brand.secondary",
        "color.brand.accent",
        "color.brand.secondary-soft",
        "color.brand.accent-soft",
        "color.surface.canvas",
        "color.surface.subtle",
        "color.surface.muted",
        "color.surface.inverse",
        "color.surface.inverse-raised",
        "color.functional.success-soft",
        "color.functional.warning-soft",
        "color.functional.error-soft",
    ):
        assert surface in BACKGROUND_ROLES, surface


def test_badge_text_on_its_soft_background_clears_aa_body(cells) -> None:
    # These are the "badge" pairs the chapter prescribes; a small badge label is
    # body-size text, so 4.5:1 is the bar, not 3:1.
    for text, surface in (
        ("color.functional.success", "color.functional.success-soft"),
        ("color.functional.warning", "color.functional.warning-soft"),
        ("color.functional.error", "color.functional.error-soft"),
        ("color.functional.info", "color.functional.info-soft"),
        ("color.brand.secondary", "color.brand.secondary-soft"),
        ("color.brand.accent", "color.brand.accent-soft"),
    ):
        cell = next(c for c in cells if c.text == text and c.surface == surface)
        assert cell.verdict == BODY_OK, (text, surface, round(cell.ratio, 3))


def test_forbidden_list_is_not_empty_and_all_have_reasons(cells) -> None:
    banned = forbidden_pairs(cells)
    assert banned
    assert all(c.reason for c in banned)


def test_no_brand_surface_uses_dark_body_text(cells) -> None:
    for surface in ("color.brand.primary", "color.brand.secondary", "color.surface.inverse"):
        cell = next(c for c in cells if c.text == "color.text.primary" and c.surface == surface)
        assert cell.verdict != BODY_OK
