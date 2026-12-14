"""The Figma hand-off page: one SVG with every token as a named group."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from brand.system import ALL_TOKENS, BY_NAME
from scripts.build_figma_spec import build_svg

ROOT = Path(__file__).resolve().parent.parent
NS = "{http://www.w3.org/2000/svg}"


@pytest.fixture(scope="module")
def svg_root() -> ET.Element:
    return ET.fromstring(build_svg())


def test_svg_is_well_formed_and_sized(svg_root: ET.Element) -> None:
    assert svg_root.tag == f"{NS}svg"
    assert int(svg_root.get("width", "0")) > 800
    assert int(svg_root.get("height", "0")) > 1200


def test_every_token_is_a_named_group(svg_root: ET.Element) -> None:
    ids = {group.get("id") for group in svg_root.iter(f"{NS}g")}
    for token in ALL_TOKENS:
        assert token.name in ids, token.name


def test_every_colour_is_drawn_with_its_hex_and_rgb(svg_root: ET.Element) -> None:
    fills = {rect.get("fill") for rect in svg_root.iter(f"{NS}rect")}
    for token in ALL_TOKENS:
        assert token.value in fills, token.name
    text = "".join(node.text or "" for node in svg_root.iter(f"{NS}text"))
    for token in ALL_TOKENS:
        r, g, b = BY_NAME[token.name].value[1:3], BY_NAME[token.name].value[3:5], BY_NAME[token.name].value[5:7]
        assert f"rgb({int(r, 16)}, {int(g, 16)}, {int(b, 16)})" in text, token.name


def test_contrast_pairs_are_labelled_with_a_floored_ratio(svg_root: ET.Element) -> None:
    text = "".join(node.text or "" for node in svg_root.iter(f"{NS}text"))
    assert "7.61" in text
    assert "7.62" not in text
    assert "AA body" in text


def test_committed_svg_matches_the_generator() -> None:
    path = ROOT / "out" / "brand-color-spec.svg"
    assert path.exists(), "run scripts/build_all.py"
    assert path.read_text(encoding="utf-8") == build_svg()
