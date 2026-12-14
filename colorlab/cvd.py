"""Colour-vision-deficiency (CVD) simulation for red-green dichromacy.

Model
-----
We use the Machado, Oliveira & Fernandes (2009) severity-1.0 matrices for
protanopia and deuteranopia, applied in linear-light sRGB. The paper gives
matrices for severity 0.0 .. 1.0; severity 0.0 is the identity, so we can
interpolate to model anomalous trichromacy (protanomaly / deuteranomaly),
which is the far more common condition (about 5 % of men for deuteranomaly
against roughly 1 % for deuteranopia).

Reference
---------
Machado, G. M., Oliveira, M. M., & Fernandes, L. A. F. (2009). "A
physiologically-based model for simulation of color vision deficiency."
IEEE Transactions on Visualization and Computer Graphics, 15(6), 1291-1298.
"""

from __future__ import annotations

from typing import Literal

from .wcag import RGB, parse_hex, to_hex

CvdType = Literal["protanopia", "deuteranopia"]

# Severity 1.0 (dichromacy) matrices on linear-light RGB.
MATRICES: dict[str, tuple[tuple[float, float, float], ...]] = {
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
}

IDENTITY: tuple[tuple[float, float, float], ...] = (
    (1.0, 0.0, 0.0),
    (0.0, 1.0, 0.0),
    (0.0, 0.0, 1.0),
)


def _linearise(value: int) -> float:
    c = value / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _encode(value: float) -> int:
    value = max(0.0, min(1.0, value))
    out = 12.92 * value if value <= 0.0031308 else 1.055 * value ** (1 / 2.4) - 0.055
    return max(0, min(255, int(round(out * 255))))


def matrix_for(cvd: CvdType, severity: float = 1.0) -> tuple[tuple[float, float, float], ...]:
    """Blend the identity with the dichromacy matrix for a given severity."""
    if cvd not in MATRICES:
        raise ValueError(f"unknown CVD type: {cvd!r}")
    if not 0.0 <= severity <= 1.0:
        raise ValueError("severity must be inside 0.0 .. 1.0")
    full = MATRICES[cvd]
    rows: list[tuple[float, float, float]] = []
    for i in range(3):
        row: tuple[float, float, float] = (
            IDENTITY[i][0] + (full[i][0] - IDENTITY[i][0]) * severity,
            IDENTITY[i][1] + (full[i][1] - IDENTITY[i][1]) * severity,
            IDENTITY[i][2] + (full[i][2] - IDENTITY[i][2]) * severity,
        )
        rows.append(row)
    return tuple(rows)


def simulate(rgb: RGB | str, cvd: CvdType, severity: float = 1.0) -> RGB:
    """Simulate how ``rgb`` looks to a viewer with the given deficiency."""
    colour = parse_hex(rgb) if isinstance(rgb, str) else rgb
    lin = [_linearise(c) for c in colour]
    m = matrix_for(cvd, severity)
    out = [sum(m[i][j] * lin[j] for j in range(3)) for i in range(3)]
    return (_encode(out[0]), _encode(out[1]), _encode(out[2]))


def simulate_hex(hex_value: str, cvd: CvdType, severity: float = 1.0) -> str:
    """Simulate a ``#RRGGBB`` colour and return the result as ``#RRGGBB``."""
    return to_hex(simulate(hex_value, cvd, severity))
