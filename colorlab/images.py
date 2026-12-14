"""Pillow rendering of the colour chapter's figures.

Every figure is generated from the same token table as the text, so a colour
change re-renders the images instead of leaving them stale. Figures:

* ``fig-contrast-matrix.png``  — the whole matrix as a traffic-light grid
* ``fig-categorical-cvd.png``  — categorical palette under normal / protan / deutan
* ``fig-sequential-ramp.png``  — light and dark sequential ramps with luminance
* ``fig-dark-surface.png``     — a mock dark dashboard panel built from dark tokens
* ``fig-badge-pairs.png``      — functional text on its soft background
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from brand.system import (
    BACKGROUND_ROLES,
    BY_NAME,
    CATEGORICAL,
    CATEGORICAL_DARK,
    SEQUENTIAL,
    SEQUENTIAL_DARK,
    TEXT_ROLES,
)
from colorlab.cvd import simulate_hex
from colorlab.deltae import delta_e2000_hex
from colorlab.matrix import BODY_OK, FORBIDDEN, LARGE_ONLY, Cell
from colorlab.wcag import contrast_ratio, parse_hex, relative_luminance, round_ratio

# Full CJK face: the Korean-only subset is missing simplified-Chinese glyphs.
# The paths are searched in order; the first that exists wins, so the same code
# renders on the sandbox, a GitHub Actions runner (fonts-noto-cjk) and macOS.
# Set BRAND_FONT to point at a specific file. If no CJK face is found the build
# fails instead of silently drawing boxes.
FONT_ENV = "BRAND_FONT"
FONT_CANDIDATES = (
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJKkr-Regular.otf",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJKkr-Regular.ttf",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
    "C:/Windows/Fonts/msyh.ttc",
)

WHITE = (255, 255, 255)
INK = (19, 26, 34)
MUTED = (116, 128, 141)
HAIRLINE = (220, 226, 233)


_FONT_CACHE: dict[int, ImageFont.FreeTypeFont] = {}


def resolve_font_path() -> str:
    """Locate a CJK-capable font file, or fail with an actionable message."""
    import os

    override = os.environ.get(FONT_ENV)
    candidates = (override, *FONT_CANDIDATES) if override else FONT_CANDIDATES
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError(
        "no CJK font found; install one (Debian/Ubuntu: apt-get install fonts-noto-cjk) "
        f"or set {FONT_ENV} to a .ttf/.otf/.ttc path"
    )


def _font(size: int) -> ImageFont.FreeTypeFont:
    if size not in _FONT_CACHE:
        _FONT_CACHE[size] = ImageFont.truetype(resolve_font_path(), size)
    return _FONT_CACHE[size]


def _draw(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    size: int = 16,
    bold: bool = False,
    fill: tuple[int, int, int] = INK,
) -> None:
    """Draw text, faking a bold weight with a thin stroke (the CJK face has one weight)."""
    draw.text(xy, text, font=_font(size), fill=fill, stroke_width=1 if bold else 0, stroke_fill=fill)


def _short(token: str) -> str:
    return token.removeprefix("color.")


def _r(value: float) -> str:
    """Ratio as printed everywhere else: two decimals, rounded down."""
    return f"{round_ratio(value):.2f}"


def _text_size(draw: ImageDraw.ImageDraw, text: str, size: int) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=_font(size))
    return int(box[2] - box[0]), int(box[3] - box[1])


def contrast_matrix_png(cells: list[Cell], path: str, cell_w: int = 92, cell_h: int = 64) -> None:
    """Traffic-light grid: rows = text tokens, columns = surfaces (numbered)."""
    header_h = 120
    left, top = 300, header_h
    width = left + cell_w * len(BACKGROUND_ROLES) + 40
    grid_bottom = top + cell_h * len(TEXT_ROLES) + 12
    legend_cols = 4
    legend_rows = (len(BACKGROUND_ROLES) + legend_cols - 1) // legend_cols
    height = grid_bottom + 56 + legend_rows * 24
    image = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(image)
    _draw(draw, (32, 22), "对比度矩阵 · WCAG 2.1（正文 4.5:1 · 大字与图标 3:1）", 23, bold=True)
    _draw(draw, (32, 60), "✓ 正文可用    △ 仅大字与图标    × 禁用        单元格 = 实测对比值（向下取两位）", 14, fill=MUTED)

    # Column headers: a number plus the surface swatch; the legend below names them.
    for j, surface in enumerate(BACKGROUND_ROLES):
        x = left + j * cell_w
        draw.rectangle([x + 2, top - 34, x + cell_w - 3, top - 4], fill=parse_hex(BY_NAME[surface].value),
                       outline=HAIRLINE)
        label = str(j + 1)
        text_w, text_h = _text_size(draw, label, 14)
        fill_colour = (255, 255, 255) if relative_luminance(parse_hex(BY_NAME[surface].value)) < 0.45 else INK
        _draw(draw, (x + 2 + (cell_w - 5 - text_w) // 2, top - 32), label, 14, bold=True, fill=fill_colour)

    for i, text_token in enumerate(TEXT_ROLES):
        y = top + i * cell_h
        _draw(draw, (16, y + 8), _short(text_token), 15)
        _draw(draw, (16, y + 32), BY_NAME[text_token].value, 13, fill=MUTED)
        for j, surface in enumerate(BACKGROUND_ROLES):
            cell = next(c for c in cells if c.text == text_token and c.surface == surface)
            x = left + j * cell_w
            if cell.verdict == BODY_OK:
                fill, ink = (233, 246, 238), (17, 87, 52)
            elif cell.verdict == LARGE_ONLY:
                fill, ink = (255, 246, 224), (122, 74, 0)
            else:
                fill, ink = (253, 232, 230), (150, 32, 25)
            draw.rectangle([x + 2, y + 2, x + cell_w - 3, y + cell_h - 3], fill=fill, outline=HAIRLINE)
            mark = {BODY_OK: "✓", LARGE_ONLY: "△", FORBIDDEN: "×"}[cell.verdict]
            _draw(draw, (x + 12, y + 6), mark, 15, fill=ink)
            _draw(draw, (x + 12, y + 32), _r(cell.ratio), 15, fill=ink)

    # Legend: number -> token + hex, four per row, left to right.
    _draw(draw, (32, grid_bottom + 8), "列（表面）对照", 14, bold=True)
    column_width = (width - 64) // legend_cols
    for j, surface in enumerate(BACKGROUND_ROLES):
        column = j % legend_cols
        row = j // legend_cols
        x = 32 + column * column_width
        y = grid_bottom + 32 + row * 24
        draw.rectangle([x, y + 2, x + 14, y + 16], fill=parse_hex(BY_NAME[surface].value), outline=HAIRLINE)
        _draw(draw, (x + 22, y), f"{j + 1}. {_short(surface)} {BY_NAME[surface].value}", 13, fill=MUTED)

    image.save(path, optimize=True)


def palette_strip_png(colors: list[str], path: str, title: str, labels: list[str] | None = None) -> None:
    """One row of colour chips with HEX values underneath."""
    chip_w, chip_h, pad = 110, 96, 18
    width = pad * 2 + chip_w * len(colors)
    height = 200
    image = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(image)
    _draw(draw, (pad, 20), title, 22, bold=True)
    for i, colour in enumerate(colors):
        x = pad + i * chip_w
        draw.rectangle([x + 3, 74, x + chip_w - 7, 74 + chip_h], fill=parse_hex(colour), outline=HAIRLINE)
        _draw(draw, (x + 6, 74 + chip_h + 10), labels[i] if labels else colour, 14)
        lum = relative_luminance(parse_hex(colour))
        _draw(draw, (x + 6, 74 + chip_h + 32), f"L={lum:.2f}", 13, fill=MUTED)
    image.save(path, optimize=True)


def categorical_cvd_png(path: str) -> None:
    """The categorical palette as normal / protanopia / deuteranopia viewers see it."""
    colors = [t.value for t in CATEGORICAL]
    rows = [
        ("正常视觉", colors),
        ("红色盲 Protanopia", [simulate_hex(c, "protanopia") for c in colors]),
        ("绿色盲 Deuteranopia", [simulate_hex(c, "deuteranopia") for c in colors]),
    ]
    chip_w, chip_h, pad, label_w = 84, 62, 16, 210
    width = pad * 2 + label_w + chip_w * len(colors)
    height = 100 + (chip_h + 52) * len(rows) + 20
    image = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(image)
    _draw(draw, (pad, 22), "分类色板 12 色 · 红绿色盲模拟（Machado 2009，severity 1.0）", 22, bold=True)
    for r, (name, row) in enumerate(rows):
        y = 80 + r * (chip_h + 52)
        _draw(draw, (pad, y + 20), name, 16)
        for i, colour in enumerate(row):
            x = pad + label_w + i * chip_w
            draw.rectangle([x + 3, y, x + chip_w - 7, y + chip_h], fill=parse_hex(colour), outline=HAIRLINE)
            _draw(draw, (x + 5, y + chip_h + 6), colour, 12, fill=MUTED)
        pairs = [delta_e2000_hex(row[i], row[i + 1]) for i in range(len(row) - 1)]
        _draw(draw, (pad + label_w, y + chip_h + 26), f"相邻 ΔE00 最小 {min(pairs):.1f}", 13, fill=MUTED)
    image.save(path, optimize=True)


def sequential_ramp_png(path: str) -> None:
    """Light and dark sequential ramps with their luminance values."""
    light = [t.value for t in SEQUENTIAL]
    dark = [t.value for t in SEQUENTIAL_DARK]
    chip_w, chip_h, pad = 96, 82, 18
    width = pad * 2 + chip_w * max(len(light), len(dark))
    height = 340
    image = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(image)
    _draw(draw, (pad, 20), "连续色阶 7 档 · 单调亮度", 22, bold=True)
    for row, title, y in [(light, "浅色表面（浅 → 深）", 70), (dark, "深色表面（深 → 浅）", 200)]:
        _draw(draw, (pad, y), title, 15)
        for i, colour in enumerate(row):
            x = pad + i * chip_w
            draw.rectangle([x + 3, y + 28, x + chip_w - 7, y + 28 + chip_h], fill=parse_hex(colour), outline=HAIRLINE)
            _draw(draw, (x + 5, y + 28 + chip_h + 6), colour, 12, fill=MUTED)
            _draw(draw, (x + 5, y + 28 + chip_h + 26), f"L={relative_luminance(parse_hex(colour)):.3f}", 12, fill=MUTED)
    image.save(path, optimize=True)


def dark_surface_png(path: str) -> None:
    """Mock dark dashboard header + chart, built only from dark-surface tokens."""
    width, height = 1100, 430
    canvas = BY_NAME["color.surface.inverse"].value
    raised = BY_NAME["color.surface.inverse-raised"].value
    image = Image.new("RGB", (width, height), parse_hex(canvas))
    draw = ImageDraw.Draw(image)
    draw.rectangle([28, 28, width - 28, 150], fill=parse_hex(raised))
    _draw(draw, (52, 52), "会员空间使用概览", 26, bold=True, fill=parse_hex(BY_NAME["color.text.inverse-primary"].value))
    _draw(draw, (52, 98), "2026 年 12 月 · 100 家会员企业 · 单位：件", 16,
          fill=parse_hex(BY_NAME["color.text.inverse-secondary"].value))
    bars = [0.42, 0.68, 0.55, 0.86, 0.72, 0.61]
    colours = [t.value for t in CATEGORICAL_DARK][:6]
    base_y = height - 62
    for i, (value, colour) in enumerate(zip(bars, colours, strict=True)):
        x = 60 + i * 165
        h = int(value * 190)
        draw.rectangle([x, base_y - h, x + 96, base_y], fill=parse_hex(colour))
        _draw(draw, (x, base_y + 10), f"12/0{i + 1}", 13, fill=parse_hex(BY_NAME["color.text.inverse-secondary"].value))
    draw.line([40, base_y + 2, width - 40, base_y + 2], fill=(60, 72, 86), width=1)
    ratio = contrast_ratio(BY_NAME["color.text.inverse-secondary"].value, raised)
    verdict = "满足 AA 正文" if ratio >= 4.5 else "仅大字与图标"
    _draw(draw, (width - 460, 98), f"辅助文字对比 {_r(ratio)}:1（{verdict}）", 13,
          fill=parse_hex(BY_NAME["color.text.inverse-secondary"].value))
    image.save(path, optimize=True)


def badge_pairs_png(path: str) -> None:
    """Functional text on its soft background, with measured ratios."""
    states = [
        ("成功", "color.functional.success", "color.functional.success-soft", "结算完成"),
        ("警告", "color.functional.warning", "color.functional.warning-soft", "需要确认"),
        ("错误", "color.functional.error", "color.functional.error-soft", "支付失败"),
        ("信息", "color.functional.info", "color.functional.info-soft", "本月新增"),
    ]
    width, height = 760, 250
    image = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(image)
    _draw(draw, (24, 18), "状态徽标组合 · 正文对比实测", 20, bold=True)
    for i, (name, fg, bg, sample) in enumerate(states):
        x = 24 + i * 182
        draw.rounded_rectangle([x, 68, x + 162, 200], radius=12, fill=parse_hex(BY_NAME[bg].value))
        _draw(draw, (x + 18, 84), name, 18, bold=True, fill=parse_hex(BY_NAME[fg].value))
        _draw(draw, (x + 18, 118), sample, 14, fill=parse_hex(BY_NAME[fg].value))
        ratio = contrast_ratio(BY_NAME[fg].value, BY_NAME[bg].value)
        _draw(draw, (x + 18, 160), f"{_r(ratio)}:1", 13, fill=parse_hex(BY_NAME[fg].value))
    image.save(path, optimize=True)


def render_all(out_dir: str, cells: list[Cell]) -> list[Path]:
    """Render every figure into ``out_dir`` and return the paths."""
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    made: list[Path] = []
    contrast_matrix_png(cells, str(target / "fig-contrast-matrix.png"))
    made.append(target / "fig-contrast-matrix.png")
    palette_strip_png(
        [t.value for t in CATEGORICAL],
        str(target / "fig-categorical.png"),
        "分类色板 12 色（系列顺序）",
        [f"{i + 1}" for i in range(len(CATEGORICAL))],
    )
    made.append(target / "fig-categorical.png")
    categorical_cvd_png(str(target / "fig-categorical-cvd.png"))
    made.append(target / "fig-categorical-cvd.png")
    sequential_ramp_png(str(target / "fig-sequential-ramp.png"))
    made.append(target / "fig-sequential-ramp.png")
    dark_surface_png(str(target / "fig-dark-surface.png"))
    made.append(target / "fig-dark-surface.png")
    badge_pairs_png(str(target / "fig-badge-pairs.png"))
    made.append(target / "fig-badge-pairs.png")
    palette_strip_png(
        [t.value for t in CATEGORICAL_DARK],
        str(target / "fig-categorical-dark.png"),
        "深色表面用分类色板 12 色",
        [f"{i + 1}" for i in range(len(CATEGORICAL_DARK))],
    )
    made.append(target / "fig-categorical-dark.png")
    return made
