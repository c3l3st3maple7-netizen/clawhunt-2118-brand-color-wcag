#!/usr/bin/env python3
"""Render the colour chapter's Figma-importable spec page as one SVG.

Figma imports SVG as editable layers, so this file is the hand-off page: every
token appears as a named group (``<g id="color.brand.primary">``) with its
swatch, HEX and RGB, plus the chart palettes and the key contrast pairs. It is
generated from ``brand/system.py`` like the chapter, so it cannot drift.

    python3 scripts/build_figma_spec.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from brand.system import (  # noqa: E402
    ALL_TOKENS,
    BORDER,
    BRAND,
    BY_NAME,
    CATEGORICAL,
    CATEGORICAL_DARK,
    FUNCTIONAL,
    NEUTRAL,
    SEQUENTIAL,
    SEQUENTIAL_DARK,
    SURFACE,
    TEXT,
    Token,
)
from colorlab.wcag import contrast_ratio, format_ratio, parse_hex  # noqa: E402

SWATCH_W = 168
SWATCH_H = 96
CELL_W = 180
CELL_H = 128
MARGIN = 48
COLUMNS = 8
FONT = "Noto Sans CJK SC, Noto Sans CJK KR, PingFang SC, Microsoft YaHei, sans-serif"


def _row_count(tokens: tuple[Token, ...]) -> int:
    return (len(tokens) + COLUMNS - 1) // COLUMNS


def _rgb(hex_value: str) -> str:
    r, g, b = parse_hex(hex_value)
    return f"rgb({r}, {g}, {b})"


def _swatch(token: Token, x: int, y: int) -> list[str]:
    lum = sum(parse_hex(token.value)) / 3
    label_fill = "#FFFFFF" if lum < 150 else "#131A22"
    return [
        f'    <g id="{token.name}">',
        f'      <rect x="{x}" y="{y}" width="{SWATCH_W}" height="{SWATCH_H}" rx="6" fill="{token.value}"/>',
        f'      <text x="{x + 10}" y="{y + SWATCH_H - 26}" font-family="{FONT}" font-size="12" fill="{label_fill}">'
        f"{escape(token.value)}</text>",
        f'      <text x="{x + 10}" y="{y + SWATCH_H - 10}" font-family="{FONT}" font-size="10" fill="{label_fill}">'
        f"{escape(_rgb(token.value))}</text>",
        f'      <text x="{x}" y="{y + SWATCH_H + 16}" font-family="{FONT}" font-size="11" fill="#131A22">'
        f"{escape(token.name.removeprefix('color.'))}</text>",
        f'      <text x="{x}" y="{y + SWATCH_H + 30}" font-family="{FONT}" font-size="9" fill="#55616E">'
        f"{escape(token.usage[:14])}</text>",
        "    </g>",
    ]


def _family(tokens: tuple[Token, ...], title: str, y: int) -> tuple[list[str], int]:
    out = [
        f'  <g id="section-{title}">',
        f'    <text x="{MARGIN}" y="{y}" font-family="{FONT}" font-size="20" font-weight="bold" fill="#131A22">'
        f"{escape(title)}</text>",
    ]
    start = y + 24
    for index, token in enumerate(tokens):
        row, column = divmod(index, COLUMNS)
        out.extend(_swatch(token, MARGIN + column * CELL_W, start + row * CELL_H))
    height = 24 + _row_count(tokens) * CELL_H + 16
    out.append("  </g>")
    return out, y + height


KEY_PAIRS = (
    ("text.on-brand", "brand.primary"),
    ("text.primary", "surface.canvas"),
    ("text.secondary", "surface.canvas"),
    ("brand.secondary", "brand.secondary-soft"),
    ("brand.accent", "brand.accent-soft"),
    ("text.inverse-primary", "surface.inverse"),
    ("text.inverse-secondary", "surface.inverse"),
    ("text.link", "surface.canvas"),
)


def _key_pairs(y: int) -> tuple[list[str], int]:
    out = [
        '  <g id="section-contrast-pairs">',
        f'    <text x="{MARGIN}" y="{y}" font-family="{FONT}" font-size="20" font-weight="bold" fill="#131A22">'
        "Key contrast pairs (WCAG 2.1, floored to 2 decimals)</text>",
    ]
    row_y = y + 26
    for text_name, surface_name in KEY_PAIRS:
        foreground = BY_NAME[f"color.{text_name}"]
        background = BY_NAME[f"color.{surface_name}"]
        ratio = contrast_ratio(foreground.value, background.value)
        grade = "AA body" if ratio >= 4.5 else ("AA large/icon" if ratio >= 3.0 else "FORBIDDEN")
        x = MARGIN
        out.append(f'    <g id="pair-{text_name}-on-{surface_name}">')
        out.append(f'      <rect x="{x}" y="{row_y}" width="560" height="40" rx="4" fill="{background.value}"/>')
        out.append(
            f'      <text x="{x + 12}" y="{row_y + 25}" font-family="{FONT}" font-size="14" fill="{foreground.value}">'
            f"{escape(foreground.name)} on {escape(background.name)}</text>"
        )
        out.append(
            f'      <text x="{x + 580}" y="{row_y + 25}" font-family="{FONT}" font-size="13" fill="#131A22">'
            f"{format_ratio(ratio)} · {grade}</text>"
        )
        out.append("    </g>")
        row_y += 48
    out.append("  </g>")
    return out, row_y + 16


def build_svg() -> str:
    """Return the whole spec page as an SVG document."""
    width = MARGIN * 2 + COLUMNS * CELL_W
    y = 150
    body: list[str] = []

    header = [
        f'  <rect x="0" y="0" width="{width}" height="110" fill="#12539E"/>',
        f'  <text x="{MARGIN}" y="52" font-family="{FONT}" font-size="30" font-weight="bold" fill="#FFFFFF">'
        "会员空间平台 · 品牌规范 色彩章节（S6-BRAND-002 修订版）</text>",
        f'  <text x="{MARGIN}" y="84" font-family="{FONT}" font-size="14" fill="#E8F0FA">'
        f"Brand colour tokens · {len(ALL_TOKENS)} colours · source: tokens/color.tokens.json · "
        "generated by scripts/build_figma_spec.py</text>",
    ]

    for tokens, title in (
        (BRAND, "Brand"),
        (NEUTRAL, "Neutral ramp"),
        (TEXT, "Text"),
        (FUNCTIONAL, "Functional"),
        (SURFACE, "Surface"),
        (BORDER, "Border"),
        (CATEGORICAL, "Chart · categorical (series order)"),
        (CATEGORICAL_DARK, "Chart · categorical on dark"),
        (SEQUENTIAL, "Chart · sequential (light surface)"),
        (SEQUENTIAL_DARK, "Chart · sequential on dark"),
    ):
        block, y = _family(tokens, title, y)
        body.extend(block)

    pairs, y = _key_pairs(y)
    body.extend(pairs)
    height = y + MARGIN

    return "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">',
            f'  <rect width="{width}" height="{height}" fill="#FFFFFF"/>',
            *header,
            *body,
            "</svg>",
            "",
        ]
    )


def main() -> int:
    target = ROOT / "out" / "brand-color-spec.svg"
    target.parent.mkdir(parents=True, exist_ok=True)
    svg = build_svg()
    target.write_text(svg, encoding="utf-8")
    print(f"svg      : {len(ALL_TOKENS)} token groups, {target.stat().st_size} bytes -> out/brand-color-spec.svg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
