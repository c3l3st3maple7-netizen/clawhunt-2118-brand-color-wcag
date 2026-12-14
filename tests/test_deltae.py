"""CIEDE2000 and CIELAB, checked against Sharma, Wu & Dalal (2005) test data."""

from __future__ import annotations

import math

import pytest

from colorlab.deltae import (
    delta_e76,
    delta_e2000,
    delta_e2000_hex,
    luminance_difference,
    rgb_to_lab,
)

# Published CIEDE2000 test pairs (Sharma et al. 2005, table 1).
SHARMA = [
    ((50.0000, 2.6772, -79.7751), (50.0000, 0.0000, -82.7485), 2.0425),
    ((50.0000, 3.1571, -77.2803), (50.0000, 0.0000, -82.7485), 2.8615),
    ((50.0000, 2.8361, -74.0200), (50.0000, 0.0000, -82.7485), 3.4412),
    ((50.0000, -1.3802, -84.2814), (50.0000, 0.0000, -82.7485), 1.0000),
    ((50.0000, -0.9009, -85.5211), (50.0000, 0.0000, -82.7485), 1.0000),
    ((50.0000, 0.0000, 0.0000), (50.0000, -1.0000, 2.0000), 2.3669),
    ((50.0000, 2.4900, -0.0010), (50.0000, -2.4900, 0.0009), 7.1792),
    ((50.0000, 2.4900, -0.0010), (50.0000, -2.4900, 0.0011), 7.2195),
    ((50.0000, -0.0010, 2.4900), (50.0000, 0.0009, -2.4900), 4.8045),
    ((50.0000, -0.0010, 2.4900), (50.0000, 0.0011, -2.4900), 4.7461),
    ((50.0000, 2.5000, 0.0000), (50.0000, 0.0000, -2.5000), 4.3065),
    ((50.0000, 2.5000, 0.0000), (73.0000, 25.0000, -18.0000), 27.1492),
    ((50.0000, 2.5000, 0.0000), (61.0000, -5.0000, 29.0000), 22.8977),
    ((50.0000, 2.5000, 0.0000), (56.0000, -27.0000, -3.0000), 31.9030),
    ((50.0000, 2.5000, 0.0000), (58.0000, 24.0000, 15.0000), 19.4535),
    ((50.0000, 2.5000, 0.0000), (50.0000, 3.1736, 0.5854), 1.0000),
    ((50.0000, 2.5000, 0.0000), (50.0000, 3.2972, 0.0000), 1.0000),
    ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
    ((63.0109, -31.0961, -5.8663), (62.8187, -29.7946, -4.0864), 1.2630),
    ((2.0776, 0.0795, -1.1350), (0.9033, -0.0636, -0.5514), 0.9082),
]


@pytest.mark.parametrize(("lab1", "lab2", "expected"), SHARMA)
def test_ciede2000_matches_published_values(lab1, lab2, expected) -> None:
    assert delta_e2000(lab1, lab2) == pytest.approx(expected, abs=1e-4)
    assert delta_e2000(lab2, lab1) == pytest.approx(expected, abs=1e-4)


def test_white_is_lab_100_0_0() -> None:
    lightness, a, b = rgb_to_lab("#FFFFFF")
    assert lightness == pytest.approx(100.0, abs=0.02)
    assert a == pytest.approx(0.0, abs=0.02)
    assert b == pytest.approx(0.0, abs=0.02)


def test_black_is_lab_zero() -> None:
    assert rgb_to_lab("#000000") == pytest.approx((0.0, 0.0, 0.0), abs=1e-6)


def test_identical_colours_have_zero_difference() -> None:
    assert delta_e2000_hex("#12539E", "#12539E") == pytest.approx(0.0, abs=1e-9)
    assert delta_e76(rgb_to_lab("#12539E"), rgb_to_lab("#12539E")) == pytest.approx(0.0)


def test_difference_is_symmetric_for_hex_inputs() -> None:
    assert delta_e2000_hex("#12539E", "#56A8D6") == pytest.approx(delta_e2000_hex("#56A8D6", "#12539E"))


def test_dark_and_light_of_the_same_hue_differ_mostly_in_lightness() -> None:
    assert delta_e2000_hex("#EAF1F9", "#103C78") > 40


def test_luminance_difference_is_bounded() -> None:
    assert luminance_difference("#FFFFFF", "#000000") == pytest.approx(1.0)
    assert luminance_difference("#12539E", "#12539E") == 0.0


def test_ciede2000_is_not_plain_euclid() -> None:
    # Two pairs with the same E76 distance but different E00: the hue weighting
    # must move the value, otherwise the implementation is a stub.
    pair_a = ((50.0, 0.0, 0.0), (50.0, 10.0, 0.0))
    pair_b = ((50.0, 0.0, 0.0), (56.0, 8.0, 0.0))
    assert math.isclose(delta_e76(*pair_a), 10.0, abs_tol=1e-9)
    assert delta_e76(*pair_b) == pytest.approx(10.0)
    assert not math.isclose(delta_e2000(*pair_a), delta_e2000(*pair_b), rel_tol=1e-3)
