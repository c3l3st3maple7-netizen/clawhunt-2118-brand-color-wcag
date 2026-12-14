"""WCAG 2.1 contrast maths (relative luminance, contrast ratio, level lookup).

Spec: W3C Recommendation "Web Content Accessibility Guidelines (WCAG) 2.1",
sections 1.4.3 (Contrast Minimum), 1.4.6 (Enhanced) and 1.4.11 (Non-text Contrast).
The luminance formula is the one defined in section "relative luminance":

    L = 0.2126 R + 0.7152 G + 0.0722 B     (R, G, B linearised, 0..1)

    C = (L_light + 0.05) / (L_dark + 0.05)
"""

from __future__ import annotations

from dataclasses import dataclass

RGB = tuple[int, int, int]

# Thresholds from WCAG 2.1 (AA is the level the colour chapter targets).
AA_BODY = 4.5
AA_LARGE = 3.0
AA_NON_TEXT = 3.0
AAA_BODY = 7.0
AAA_LARGE = 4.5


def parse_hex(value: str) -> RGB:
    """Parse ``#RRGGBB`` / ``#RGB`` into an ``(r, g, b)`` tuple of 0..255 ints."""
    text = value.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(ch * 2 for ch in text)
    if len(text) != 6:
        raise ValueError(f"not a hexadecimal colour: {value!r}")
    return (int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16))


def to_hex(rgb: RGB) -> str:
    """Format an ``(r, g, b)`` tuple as upper-case ``#RRGGBB``."""
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, int(round(c)))) for c in rgb))


def channel_to_linear(value: int) -> float:
    """sRGB transfer function inverse for one 0..255 channel (WCAG 2.1 definition)."""
    c = value / 255.0
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: RGB) -> float:
    """WCAG 2.1 relative luminance of an sRGB colour."""
    r, g, b = (channel_to_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: RGB | str, bg: RGB | str) -> float:
    """Contrast ratio between two colours, in the range 1.0 .. 21.0."""
    a = parse_hex(fg) if isinstance(fg, str) else fg
    b = parse_hex(bg) if isinstance(bg, str) else bg
    la, lb = relative_luminance(a), relative_luminance(b)
    lighter, darker = max(la, lb), min(la, lb)
    return (lighter + 0.05) / (darker + 0.05)


def round_ratio(value: float) -> float:
    """Round a ratio to two decimals, always downwards.

    Rounding down keeps a table honest: ``4.499`` shows as ``4.49`` and fails AA,
    it never rounds up to a passing ``4.50``.
    """
    return int(value * 100) / 100


@dataclass(frozen=True)
class Verdict:
    """Outcome of judging one (text colour, background colour) pair."""

    ratio: float
    body_aa: bool
    large_aa: bool
    body_aaa: bool
    non_text_aa: bool

    @property
    def level(self) -> str:
        if self.body_aaa:
            return "AAA"
        if self.body_aa:
            return "AA"
        if self.large_aa:
            return "AA-Large"
        if self.non_text_aa:
            return "AA-NonText"
        return "FAIL"


def judge(fg: RGB | str, bg: RGB | str) -> Verdict:
    """Judge one pair against every threshold the chapter uses."""
    ratio = contrast_ratio(fg, bg)
    return Verdict(
        ratio=ratio,
        body_aa=ratio >= AA_BODY,
        large_aa=ratio >= AA_LARGE,
        body_aaa=ratio >= AAA_BODY,
        non_text_aa=ratio >= AA_NON_TEXT,
    )


def format_ratio(value: float) -> str:
    """Render a ratio the way the chapter prints it: ``12.63:1``."""
    return f"{round_ratio(value) + 0.0:.2f}:1"
