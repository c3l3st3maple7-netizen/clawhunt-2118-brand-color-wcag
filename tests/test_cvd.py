"""CVD simulation (Machado 2009 matrices)."""

from __future__ import annotations

import pytest

from colorlab.cvd import IDENTITY, matrix_for, simulate, simulate_hex
from colorlab.deltae import delta_e2000_hex
from colorlab.wcag import parse_hex


def test_severity_zero_is_the_identity_transform() -> None:
    assert matrix_for("deuteranopia", 0.0) == IDENTITY
    assert simulate_hex("#12539E", "deuteranopia", 0.0) == "#12539E"
    assert simulate_hex("#C7561B", "protanopia", 0.0) == "#C7561B"


def test_greys_survive_the_simulation() -> None:
    # A colour with no chroma stays where it is (within one 8-bit step).
    for grey in ("#000000", "#404040", "#808080", "#C2C2C2", "#FFFFFF"):
        original = parse_hex(grey)
        simulated = simulate(grey, "deuteranopia")
        assert all(abs(a - b) <= 2 for a, b in zip(original, simulated, strict=True)), (grey, simulated)


def test_pure_red_under_deuteranopia_hits_the_documented_value() -> None:
    # Machado severity-1.0 deuteranopia matrix applied to linear #FF0000.
    assert simulate_hex("#FF0000", "deuteranopia") == "#A39000"


def test_pure_red_under_protanopia_hits_the_documented_value() -> None:
    assert simulate_hex("#FF0000", "protanopia") == "#6D5F00"


def test_red_and_green_collapse_under_red_green_deficiency() -> None:
    red, green = "#C7561B", "#0F7B6C"
    normal = delta_e2000_hex(red, green)
    deut = delta_e2000_hex(simulate_hex(red, "deuteranopia"), simulate_hex(green, "deuteranopia"))
    prot = delta_e2000_hex(simulate_hex(red, "protanopia"), simulate_hex(green, "protanopia"))
    assert deut < normal and prot < normal


def test_severity_is_monotonic() -> None:
    mild = simulate_hex("#C7561B", "deuteranopia", 0.25)
    middling = simulate_hex("#C7561B", "deuteranopia", 0.5)
    full = simulate_hex("#C7561B", "deuteranopia", 1.0)
    assert len({mild, middling, full}) == 3
    assert delta_e2000_hex("#C7561B", mild) < delta_e2000_hex("#C7561B", full)


def test_out_of_range_severity_is_rejected() -> None:
    with pytest.raises(ValueError):
        matrix_for("deuteranopia", 1.5)
    with pytest.raises(ValueError):
        matrix_for("achromatopsia", 1.0)  # type: ignore[arg-type]


def test_output_is_always_a_valid_hex_colour() -> None:
    for colour in ("#FFFFFF", "#000000", "#12539E", "#E0A020", "#7BBFA0"):
        for kind in ("protanopia", "deuteranopia"):
            result = simulate_hex(colour, kind)
            assert len(result) == 7 and result.startswith("#")
            parse_hex(result)
