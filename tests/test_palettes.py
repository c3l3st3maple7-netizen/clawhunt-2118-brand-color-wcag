"""Palette guarantees: size, CVD adjacency, sequential monotonicity."""

from __future__ import annotations

import pytest

from brand.system import (
    CATEGORICAL,
    CATEGORICAL_DARK,
    categorical,
    categorical_dark,
    sequential,
    sequential_dark,
)
from colorlab.chapter import MIN_ADJACENT_DE, MIN_SEQUENTIAL_DE
from colorlab.cvd import simulate_hex
from colorlab.deltae import delta_e2000_hex
from colorlab.wcag import parse_hex, relative_luminance


def test_categorical_has_at_least_eight_colours() -> None:
    assert len(CATEGORICAL) >= 8
    assert len(CATEGORICAL) == 12
    assert len(CATEGORICAL_DARK) == 12


def test_no_duplicate_colours_inside_a_palette() -> None:
    for palette in (categorical(), categorical_dark(), sequential(), sequential_dark()):
        assert len(palette) == len(set(palette))


def test_adjacent_categorical_colours_are_distinguishable_in_all_three_views(cat_checks) -> None:
    for check in cat_checks:
        for left, right, norm, prot, deut, _lum in check.pairs:
            assert min(norm, prot, deut) >= MIN_ADJACENT_DE, (check.name, left, right, norm, prot, deut)


def test_categorical_check_reports_its_worst_pair(cat_checks) -> None:
    for check in cat_checks:
        worst = min(min(p[2], p[3], p[4]) for p in check.pairs)
        assert check.worst == pytest.approx(worst)
        assert check.worst >= MIN_ADJACENT_DE


def test_categorical_order_survives_severity_half(cat_checks) -> None:
    # Anomalous trichromats (the common case) must not be worse than dichromats.
    colours = categorical()
    for i in range(len(colours) - 1):
        deut = delta_e2000_hex(
            simulate_hex(colours[i], "deuteranopia", 0.5), simulate_hex(colours[i + 1], "deuteranopia", 0.5)
        )
        assert deut >= MIN_ADJACENT_DE


def test_sequential_is_monotonic_in_luminance() -> None:
    light = [relative_luminance(parse_hex(c)) for c in sequential()]
    assert all(a > b for a, b in zip(light, light[1:], strict=False)), light
    dark = [relative_luminance(parse_hex(c)) for c in sequential_dark()]
    assert all(a < b for a, b in zip(dark, dark[1:], strict=False)), dark


def test_sequential_steps_are_big_enough_to_see() -> None:
    light = [relative_luminance(parse_hex(c)) for c in sequential()]
    assert min(a - b for a, b in zip(light, light[1:], strict=False)) >= 0.03


def test_sequential_adjacent_difference(seq_checks) -> None:
    for check in seq_checks:
        assert check.worst >= MIN_SEQUENTIAL_DE, check.name


def test_dark_categorical_is_lighter_than_the_light_one_on_average() -> None:
    light = sum(relative_luminance(parse_hex(c)) for c in categorical()) / 12
    dark = sum(relative_luminance(parse_hex(c)) for c in categorical_dark()) / 12
    assert dark > light


def test_chart_tokens_are_exposed_in_series_order() -> None:
    assert categorical() == [t.value for t in CATEGORICAL]
    assert categorical_dark() == [t.value for t in CATEGORICAL_DARK]
    assert sequential()[0] == "#EAF1F9"
    assert sequential()[-1] == "#103C78"


def test_leading_series_are_pairwise_distinguishable(cat_checks) -> None:
    """Not just neighbours: the leading series must differ under CVD pairwise.

    The old order only guaranteed adjacency; series 2/7 were 4.5 dE apart and
    series 3/9 were 2.4 apart under protanopia/deuteranopia, so a 7- or
    9-series chart could show two series that look identical.
    """
    from colorlab.chapter import pairwise_min, safe_prefix

    assert safe_prefix(categorical()) >= 8
    assert safe_prefix(categorical_dark()) >= 6
    for palette in (categorical(), categorical_dark()):
        k = safe_prefix(palette)
        assert k >= 2
        assert pairwise_min(palette, k) >= MIN_ADJACENT_DE
        if k < len(palette):
            assert pairwise_min(palette, k + 1) < MIN_ADJACENT_DE


def test_all_twelve_series_keep_adjacent_guarantee(cat_checks) -> None:
    from colorlab.chapter import pairwise_min

    for palette in (categorical(), categorical_dark()):
        # adjacent pairs only: recompute via the check objects for the light one
        assert pairwise_min(palette, 2) >= MIN_ADJACENT_DE
    for check in cat_checks:
        assert check.worst >= MIN_ADJACENT_DE
