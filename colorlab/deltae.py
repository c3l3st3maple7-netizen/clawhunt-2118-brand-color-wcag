"""Colour difference maths: sRGB -> CIELAB (D65) and CIEDE2000.

CIEDE2000 is implemented from Sharma, Wu & Dalal (2005), "The CIEDE2000
color-difference formula: implementation notes, supplementary test data, and
mathematical observations", including the hue-difference edge cases that the
paper lists (``h1'`` and ``h2'`` undefined when a chroma is zero, and the
``|h1' - h2'| > 180`` wrap).

The test suite checks the implementation against Sharma's published test data,
so a regression in the maths fails the build rather than silently changing the
colourblind-distinguishability verdicts.
"""

from __future__ import annotations

import math

from .wcag import RGB, channel_to_linear, parse_hex

# D65 standard illuminant, 2 degree observer (same white point as sRGB).
_XN = 0.95047
_YN = 1.00000
_ZN = 1.08883

Lab = tuple[float, float, float]


def rgb_to_xyz(rgb: RGB | str) -> tuple[float, float, float]:
    """sRGB (0..255) to CIE XYZ (D65)."""
    colour = parse_hex(rgb) if isinstance(rgb, str) else rgb
    r, g, b = (channel_to_linear(c) for c in colour)
    x = 0.4124564 * r + 0.3575761 * g + 0.1804375 * b
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = 0.0193339 * r + 0.1191920 * g + 0.9503041 * b
    return (x, y, z)


def _f(t: float) -> float:
    delta = 6.0 / 29.0
    if t > delta**3:
        return t ** (1.0 / 3.0)
    return t / (3 * delta**2) + 4.0 / 29.0


def rgb_to_lab(rgb: RGB | str) -> Lab:
    """sRGB (0..255) to CIELAB (D65)."""
    x, y, z = rgb_to_xyz(rgb)
    fx, fy, fz = _f(x / _XN), _f(y / _YN), _f(z / _ZN)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def delta_e76(lab1: Lab, lab2: Lab) -> float:
    """Plain CIE76 difference (Euclidean distance in CIELAB)."""
    return math.dist(lab1, lab2)


def _deg(rad: float) -> float:
    return math.degrees(rad)


def _rad(deg: float) -> float:
    return math.radians(deg)


def delta_e2000(lab1: Lab, lab2: Lab) -> float:
    """CIEDE2000 colour difference (kL = kC = kH = 1)."""
    l1, a1, b1 = lab1
    l2, a2, b2 = lab2

    cb1 = math.hypot(a1, b1)
    cb2 = math.hypot(a2, b2)
    c_bar = (cb1 + cb2) / 2.0
    c_bar7 = c_bar**7
    g = 0.5 * (1 - math.sqrt(c_bar7 / (c_bar7 + 25.0**7)))

    a1p = (1 + g) * a1
    a2p = (1 + g) * a2
    c1p = math.hypot(a1p, b1)
    c2p = math.hypot(a2p, b2)

    def hue(ap: float, bp: float, cp: float) -> float:
        if cp == 0:
            return 0.0
        h = _deg(math.atan2(bp, ap))
        return h + 360.0 if h < 0 else h

    h1p = hue(a1p, b1, c1p)
    h2p = hue(a2p, b2, c2p)

    dlp = l2 - l1
    dcp = c2p - c1p

    if c1p * c2p == 0:
        dhp = 0.0
    else:
        diff = h2p - h1p
        if abs(diff) <= 180.0:
            dhp = diff
        elif diff > 180.0:
            dhp = diff - 360.0
        else:
            dhp = diff + 360.0
    d_hp = 2.0 * math.sqrt(c1p * c2p) * math.sin(_rad(dhp) / 2.0)

    l_bar = (l1 + l2) / 2.0
    c_bar_p = (c1p + c2p) / 2.0

    if c1p * c2p == 0:
        h_bar_p = h1p + h2p
    else:
        diff = abs(h1p - h2p)
        total = h1p + h2p
        if diff <= 180.0:
            h_bar_p = total / 2.0
        elif total < 360.0:
            h_bar_p = (total + 360.0) / 2.0
        else:
            h_bar_p = (total - 360.0) / 2.0

    t = (
        1
        - 0.17 * math.cos(_rad(h_bar_p - 30.0))
        + 0.24 * math.cos(_rad(2 * h_bar_p))
        + 0.32 * math.cos(_rad(3 * h_bar_p + 6.0))
        - 0.20 * math.cos(_rad(4 * h_bar_p - 63.0))
    )
    d_theta = 30.0 * math.exp(-(((h_bar_p - 275.0) / 25.0) ** 2))
    c_bar_p7 = c_bar_p**7
    r_c = 2.0 * math.sqrt(c_bar_p7 / (c_bar_p7 + 25.0**7))
    s_l = 1.0 + (0.015 * (l_bar - 50.0) ** 2) / math.sqrt(20.0 + (l_bar - 50.0) ** 2)
    s_c = 1.0 + 0.045 * c_bar_p
    s_h = 1.0 + 0.015 * c_bar_p * t
    r_t = -math.sin(_rad(2 * d_theta)) * r_c

    term_l = dlp / s_l
    term_c = dcp / s_c
    term_h = d_hp / s_h
    return math.sqrt(term_l**2 + term_c**2 + term_h**2 + r_t * term_c * term_h)


def delta_e2000_hex(colour1: str, colour2: str) -> float:
    """Convenience wrapper: CIEDE2000 between two ``#RRGGBB`` strings."""
    return delta_e2000(rgb_to_lab(colour1), rgb_to_lab(colour2))


def luminance_difference(colour1: str, colour2: str) -> float:
    """Absolute difference in WCAG relative luminance (a grey-scale proxy)."""
    from .wcag import relative_luminance

    return abs(relative_luminance(parse_hex(colour1)) - relative_luminance(parse_hex(colour2)))
