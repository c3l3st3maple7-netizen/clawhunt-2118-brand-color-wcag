"""WCAG 2.1 contrast maths."""

from __future__ import annotations

import pytest

from colorlab.wcag import (
    AA_BODY,
    AA_LARGE,
    AAA_BODY,
    contrast_ratio,
    format_ratio,
    judge,
    parse_hex,
    relative_luminance,
    round_ratio,
    to_hex,
)


def test_black_on_white_is_the_maximum_ratio() -> None:
    assert contrast_ratio("#000000", "#FFFFFF") == pytest.approx(21.0, abs=1e-9)


def test_identical_colours_are_one_to_one() -> None:
    assert contrast_ratio("#12539E", "#12539E") == 1.0


def test_ratio_is_symmetric() -> None:
    assert contrast_ratio("#12539E", "#FFFFFF") == pytest.approx(contrast_ratio("#FFFFFF", "#12539E"))


def test_known_grey_meets_aa_by_a_hair() -> None:
    # #767676 on white is the canonical "just passes AA" grey (4.54:1).
    assert contrast_ratio("#767676", "#FFFFFF") == pytest.approx(4.54, abs=0.01)


def test_relative_luminance_bounds() -> None:
    assert relative_luminance((0, 0, 0)) == 0.0
    assert relative_luminance((255, 255, 255)) == pytest.approx(1.0)


def test_parse_accepts_short_and_long_hex() -> None:
    assert parse_hex("#fff") == (255, 255, 255)
    assert parse_hex("12539E") == (18, 83, 158)
    assert parse_hex("#12539e") == (18, 83, 158)


def test_parse_rejects_garbage() -> None:
    with pytest.raises(ValueError):
        parse_hex("#12345")
    with pytest.raises(ValueError):
        parse_hex("blue")


def test_to_hex_round_trips() -> None:
    assert to_hex(parse_hex("#0F7B6C")) == "#0F7B6C"


def test_round_ratio_never_rounds_up_over_a_threshold() -> None:
    assert round_ratio(4.499) == 4.49
    assert round_ratio(4.5) == 4.5
    assert round_ratio(3.0) == 3.0


def test_judge_levels() -> None:
    assert judge("#000000", "#FFFFFF").level == "AAA"
    body = judge("#55616E", "#FFFFFF")
    assert body.body_aa and body.ratio >= AA_BODY
    large = judge("#74808D", "#EEF1F5")
    assert large.level == "AA-Large" and not large.body_aa
    assert large.ratio >= AA_LARGE
    assert judge("#9AA5B1", "#FFFFFF").level == "FAIL"
    strict = judge("#000000", "#FFFFFF")
    assert strict.body_aaa and strict.ratio >= AAA_BODY


def test_format_ratio() -> None:
    assert format_ratio(12.632) == "12.63:1"


@pytest.mark.parametrize("hex_value", ["#12539E", "#E8F0FA", "#131A22", "#E7F4EC"])
def test_ratio_stays_inside_the_mathematical_range(hex_value: str) -> None:
    for background in ("#FFFFFF", "#131A22", hex_value):
        assert 1.0 <= contrast_ratio(hex_value, background) <= 21.0
