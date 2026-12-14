"""Contrast matrix: every text colour against every surface it can sit on."""

from __future__ import annotations

import csv
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from brand.system import BACKGROUND_ROLES, BY_NAME, FORBIDDEN_BY_SEMANTICS, TEXT_ROLES
from colorlab.wcag import AA_BODY, AA_LARGE, contrast_ratio, round_ratio

BODY_OK = "正文可用"
LARGE_ONLY = "仅大字与图标"
FORBIDDEN = "禁用"


@dataclass(frozen=True)
class Cell:
    """One (text token, surface token) combination."""

    text: str
    surface: str
    ratio: float
    verdict: str
    reason: str
    semantic: bool = False

    @property
    def passes_body(self) -> bool:
        return self.verdict == BODY_OK

    @property
    def passes_large(self) -> bool:
        return self.verdict in (BODY_OK, LARGE_ONLY)


def _semantic_ban(text: str, surface: str) -> str | None:
    for banned_text, banned_surface, reason in FORBIDDEN_BY_SEMANTICS:
        if banned_text == text and banned_surface == surface:
            return reason
    return None


def classify(text: str, surface: str) -> Cell:
    """Judge one combination against WCAG 2.1 and the chapter's semantic bans."""
    ratio = contrast_ratio(BY_NAME[text].value, BY_NAME[surface].value)
    ban = _semantic_ban(text, surface)
    if ban is not None:
        return Cell(text=text, surface=surface, ratio=ratio, verdict=FORBIDDEN, reason=ban, semantic=True)
    if ratio >= AA_BODY:
        return Cell(text, surface, ratio, BODY_OK, f"满足 AA 正文 {AA_BODY}:1")
    if ratio >= AA_LARGE:
        # AA_LARGE and AA_NON_TEXT are both 3.0 in WCAG 2.1, so this one branch
        # covers "large text" and "icon/border" cells alike.
        return Cell(text, surface, ratio, LARGE_ONLY, f"满足 AA 大字与图标 {AA_LARGE}:1，仅限大字与图标")
    return Cell(text, surface, ratio, FORBIDDEN, f"低于 {AA_LARGE}:1")


def build_matrix() -> list[Cell]:
    """All text × surface combinations, in the declared row/column order."""
    return [classify(text, surface) for text in TEXT_ROLES for surface in BACKGROUND_ROLES]


def summary(cells: list[Cell]) -> dict[str, int]:
    """Counts used by the chapter's summary sentence."""
    return {
        "total": len(cells),
        "body": sum(1 for c in cells if c.verdict == BODY_OK),
        "large_only": sum(1 for c in cells if c.verdict == LARGE_ONLY),
        "forbidden": sum(1 for c in cells if c.verdict == FORBIDDEN),
        "forbidden_semantic": sum(1 for c in cells if c.verdict == FORBIDDEN and c.semantic),
    }


def _mark(cell: Cell) -> str:
    if cell.verdict == BODY_OK:
        return "✓"
    if cell.verdict == LARGE_ONLY:
        return "△"
    return "✕"


def to_csv(path: str, cells: list[Cell]) -> None:
    """Write the long-form matrix (one row per combination) as UTF-8 CSV."""
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["text_token", "text_hex", "surface_token", "surface_hex", "contrast_ratio", "verdict", "note"])
        for cell in cells:
            writer.writerow(
                [
                    cell.text,
                    BY_NAME[cell.text].value,
                    cell.surface,
                    BY_NAME[cell.surface].value,
                    f"{round_ratio(cell.ratio):.2f}",
                    cell.verdict,
                    cell.reason,
                ]
            )


def to_markdown(cells: list[Cell], short_name: Callable[[str], str]) -> str:
    """Render the matrix as a Markdown table (rows = text, columns = surface)."""
    surfaces = list(BACKGROUND_ROLES)
    lines: list[str] = []
    header = "| 文字 token（HEX） | " + " | ".join(short_name(s) for s in surfaces) + " |"
    lines.append(header)
    lines.append("|---|" + "|".join(["---:"] * len(surfaces)) + "|")
    index = {(c.text, c.surface): c for c in cells}
    for text in TEXT_ROLES:
        row = [f"`{short_name(text)}` {BY_NAME[text].value}"]
        for surface in surfaces:
            cell = index[(text, surface)]
            row.append(f"{_mark(cell)} {round_ratio(cell.ratio):.2f}")
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    lines.append("图例：✓ 正文可用（≥4.5:1）· △ 仅限大字（≥18.66px 粗体或 ≥24px）与图标（≥3:1）· ✕ 禁用")
    return "\n".join(lines)


def to_matrix_csv(path: str, cells: list[Cell]) -> None:
    """Write the wide matrix (first column text token, then one column per surface)."""
    surfaces = list(BACKGROUND_ROLES)
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["text_token", *surfaces])
        index = {(c.text, c.surface): c for c in cells}
        for text in TEXT_ROLES:
            writer.writerow([text, *[f"{round_ratio(index[(text, s)].ratio):.2f}" for s in surfaces]])


def forbidden_pairs(cells: list[Cell]) -> list[Cell]:
    """Combinations the chapter forbids, with the reason attached."""
    return [c for c in cells if c.verdict == FORBIDDEN]


def allowed_pairs_by_surface(cells: list[Cell]) -> dict[str, list[str]]:
    """Surface token -> text tokens that are safe for body copy on it."""
    out: dict[str, list[str]] = {s: [] for s in BACKGROUND_ROLES}
    for cell in cells:
        if cell.verdict == BODY_OK:
            out[cell.surface].append(cell.text)
    return out
