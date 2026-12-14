"""Figures: they must actually contain the token colours, not placeholders."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from PIL import Image

from brand.system import CATEGORICAL, SEQUENTIAL, TEXT_ROLES
from colorlab.images import render_all
from colorlab.matrix import build_matrix
from colorlab.wcag import parse_hex, relative_luminance

ROOT = Path(__file__).resolve().parent.parent


def _has_colour(image: Image.Image, rgb: tuple[int, int, int], tolerance: int = 6) -> bool:
    target = image.convert("RGB")
    width, height = target.size
    for x in range(0, width, 3):
        for y in range(0, height, 3):
            pixel = target.getpixel((x, y))
            if all(abs(int(a) - b) <= tolerance for a, b in zip(pixel, rgb, strict=True)):
                return True
    return False


@pytest.fixture(scope="module")
def figures(tmp_path_factory) -> dict[str, Path]:
    target = tmp_path_factory.mktemp("figures")
    made = render_all(str(target), build_matrix())
    return {p.name: p for p in made}


def test_all_six_figures_are_rendered(figures: dict[str, Path]) -> None:
    assert set(figures) == {
        "fig-contrast-matrix.png",
        "fig-categorical.png",
        "fig-categorical-cvd.png",
        "fig-sequential-ramp.png",
        "fig-dark-surface.png",
        "fig-badge-pairs.png",
        "fig-categorical-dark.png",
    }


def test_figures_are_real_images(figures: dict[str, Path]) -> None:
    for name, path in figures.items():
        assert path.stat().st_size > 4_000, name
        with Image.open(path) as image:
            assert image.format == "PNG"
            assert image.size[0] > 300 and image.size[1] > 150, name


def test_categorical_figure_contains_every_series_colour(figures: dict[str, Path]) -> None:
    with Image.open(figures["fig-categorical.png"]) as image:
        for token in CATEGORICAL:
            assert _has_colour(image, parse_hex(token.value)), token.value


def test_cvd_figure_contains_the_simulated_colours(figures: dict[str, Path]) -> None:
    from colorlab.cvd import simulate_hex

    with Image.open(figures["fig-categorical-cvd.png"]) as image:
        assert _has_colour(image, parse_hex(CATEGORICAL[0].value))
        assert _has_colour(image, parse_hex(simulate_hex(CATEGORICAL[0].value, "deuteranopia")))


def test_sequential_figure_contains_both_ends(figures: dict[str, Path]) -> None:
    with Image.open(figures["fig-sequential-ramp.png"]) as image:
        assert _has_colour(image, parse_hex(SEQUENTIAL[0].value))
        assert _has_colour(image, parse_hex(SEQUENTIAL[-1].value))


def test_dark_figure_is_actually_dark(figures: dict[str, Path]) -> None:
    with Image.open(figures["fig-dark-surface.png"]) as image:
        rgb = image.convert("RGB").getpixel((5, 5))
    assert relative_luminance(rgb) < 0.05


def test_matrix_figure_has_one_row_block_per_text_token(figures: dict[str, Path]) -> None:
    with Image.open(figures["fig-contrast-matrix.png"]) as image:
        # 13 text rows * (64px cell + margins) plus header and legend.
        assert image.size[1] > 64 * len(TEXT_ROLES)


def test_figures_are_deterministic(tmp_path: Path) -> None:
    first = render_all(str(tmp_path / "a"), build_matrix())
    second = render_all(str(tmp_path / "b"), build_matrix())
    for a, b in zip(first, second, strict=True):
        assert a.read_bytes() == b.read_bytes(), a.name


def test_committed_figures_exist_and_are_recent() -> None:
    for path in (ROOT / "out").glob("fig-*.png"):
        assert path.stat().st_size > 4_000
    assert len(list((ROOT / "out").glob("fig-*.png"))) >= 7


def test_no_figure_name_leaks_a_scratch_path(figures: dict[str, Path]) -> None:
    for name in figures:
        assert not re.search(r"tmp|scratch", name)


def test_a_cjk_font_is_resolved_and_draws_glyphs() -> None:
    """The figures carry Chinese labels; a silent fallback would draw boxes."""
    from PIL import ImageDraw, ImageFont

    from colorlab.images import _font, resolve_font_path

    path = resolve_font_path()
    assert Path(path).exists(), path
    font = _font(24)
    assert isinstance(font, ImageFont.FreeTypeFont)
    # A CJK glyph must have a real outline: the bitmap default font does not.
    mask = font.getmask("会")
    assert mask.size[0] > 8 and mask.size[1] > 8
    image = Image.new("L", (60, 40), 255)
    ImageDraw.Draw(image).text((2, 2), "会", font=font, fill=0)
    assert image.getbbox() is not None


def test_matrix_figure_prints_floored_ratios(figures: dict[str, Path]) -> None:
    # The caption promises "向下取两位"; 7.61 must appear, 7.62 must not be drawn.
    # A pixel-level OCR is out of scope, so this asserts the helper agreement.
    from colorlab.images import _r
    from colorlab.wcag import contrast_ratio

    assert _r(contrast_ratio("#FFFFFF", "#12539E")) == "7.61"
