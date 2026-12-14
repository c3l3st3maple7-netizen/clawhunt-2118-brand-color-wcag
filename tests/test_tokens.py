"""Token JSON: DTCG shape, completeness and Style Dictionary compatibility."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from brand.revisions import CHANGES
from brand.system import ALL_TOKENS, BY_NAME
from colorlab.tokens import build_tokens, walk
from colorlab.wcag import contrast_ratio, parse_hex, round_ratio

ROOT = Path(__file__).resolve().parent.parent
HEX = re.compile(r"^#[0-9A-F]{6}$")


def test_every_token_is_declared_once() -> None:
    names = [t.name for t in ALL_TOKENS]
    assert len(names) == len(set(names))


def test_token_count_is_the_declared_count() -> None:
    document = build_tokens()
    assert len(walk(document)) == len(ALL_TOKENS)


def test_every_leaf_is_a_dtcg_colour() -> None:
    for name, leaf in walk(build_tokens()):
        assert leaf["$type"] == "color", name
        assert HEX.match(leaf["$value"]), name
        assert isinstance(leaf["$description"], str) and leaf["$description"].strip(), name


def test_rgb_extension_matches_the_hex_value() -> None:
    for name, leaf in walk(build_tokens()):
        rgb = leaf["$extensions"]["brand.colour"]["rgb"]
        assert tuple(rgb) == parse_hex(leaf["$value"]), name


def test_contrast_extension_matches_the_wcag_function() -> None:
    for name, leaf in walk(build_tokens()):
        measured = leaf["$extensions"]["brand.colour"]["contrastOnWhite"]
        expected = round_ratio(contrast_ratio(leaf["$value"], "#FFFFFF"))
        assert measured == pytest.approx(expected, abs=0.005), name


def test_token_paths_are_exactly_the_declared_names() -> None:
    # Regression: the tree used to be wrapped in "color" while every token name
    # already started with "color.", producing color.color.brand.primary and the
    # CSS variable --color-color-brand-primary that the chapter never promised.
    paths = [name for name, _ in walk(build_tokens())]
    for token in ALL_TOKENS:
        assert token.name in paths, token.name
    assert not any(p.startswith("color.color.") for p in paths)


def test_token_tree_has_no_empty_groups() -> None:
    def check(node: dict, path: str) -> None:
        for key, value in node.items():
            if key.startswith("$"):
                continue
            assert isinstance(value, dict) and value, f"empty group {path}.{key}"
            if "$value" not in value:
                check(value, f"{path}.{key}")

    check(build_tokens(), "color")


def test_committed_token_file_is_current() -> None:
    path = ROOT / "tokens" / "color.tokens.json"
    assert path.exists(), "run scripts/build_all.py"
    on_disk = json.loads(path.read_text(encoding="utf-8"))
    assert on_disk == build_tokens()


def test_named_tokens_the_chapter_promises_exist() -> None:
    for name in (
        "color.brand.primary",
        "color.text.secondary",
        "color.surface.inverse",
        "color.chart.categorical-12",
        "color.border.focus",
    ):
        assert name in BY_NAME


def test_every_revision_row_points_at_a_real_style() -> None:
    # Each change names at least one token that must exist in the token JSON.
    for change in CHANGES:
        text = change.after
        tokens = re.findall(r"color\.[a-z0-9.\-]+", text)
        for token in tokens:
            assert token in BY_NAME, f"change {change.n} references missing token {token}"


def test_style_dictionary_build_output_uses_the_tokens() -> None:
    css = ROOT / "build" / "css" / "colors.css"
    if not css.exists():
        pytest.skip("Style Dictionary output missing; run scripts/build_all.py")
    body = css.read_text(encoding="utf-8")
    assert "--color-brand-primary: #12539e" in body
    assert "--color-color-" not in body
    assert body.count("--color-") >= len(ALL_TOKENS)
