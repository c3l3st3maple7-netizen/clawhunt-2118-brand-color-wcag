#!/usr/bin/env python3
"""Regenerate every derived artefact of the colour chapter.

    python3 scripts/build_all.py            # tokens, matrices, figures, chapter
    python3 scripts/build_all.py --skip-sd  # skip the Style Dictionary build

The script is deterministic: running it twice on the same ``brand/`` sources
produces byte-identical JSON, CSV and Markdown (the PNGs are deterministic
too, but Pillow may re-encode them differently across versions).
"""

from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from brand.system import CATEGORICAL, CATEGORICAL_DARK, SEQUENTIAL, SEQUENTIAL_DARK  # noqa: E402
from colorlab.chapter import PaletteCheck, build_chapter, build_revision_diff, palette_check  # noqa: E402
from colorlab.cvd import simulate_hex  # noqa: E402
from colorlab.images import render_all  # noqa: E402
from colorlab.matrix import build_matrix, summary, to_csv, to_matrix_csv  # noqa: E402
from colorlab.tokens import dump  # noqa: E402
from scripts.build_figma_spec import build_svg  # noqa: E402

OUT = ROOT / "out"
DOCS = ROOT / "docs"
TOKENS = ROOT / "tokens"


def write_cvd_csv(path: Path, checks: tuple[PaletteCheck, ...]) -> None:
    """Long-form adjacent-pair colour difference table."""
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "palette",
                "left_index",
                "right_index",
                "left_hex",
                "right_hex",
                "protanopia_left",
                "protanopia_right",
                "deuteranopia_left",
                "deuteranopia_right",
                "delta_e_normal",
                "delta_e_protanopia",
                "delta_e_deuteranopia",
                "luminance_difference",
            ]
        )
        for check in checks:
            colors = check_palette(check.name)
            for left, right, norm, prot, deut, lum in check.pairs:
                writer.writerow(
                    [
                        check.name,
                        left,
                        right,
                        colors[left - 1],
                        colors[right - 1],
                        simulate_hex(colors[left - 1], "protanopia"),
                        simulate_hex(colors[right - 1], "protanopia"),
                        simulate_hex(colors[left - 1], "deuteranopia"),
                        simulate_hex(colors[right - 1], "deuteranopia"),
                        f"{norm:.3f}",
                        f"{prot:.3f}",
                        f"{deut:.3f}",
                        f"{lum:.4f}",
                    ]
                )


PALETTES = {
    "分类色板（浅色）": CATEGORICAL,
    "分类色板（深色）": CATEGORICAL_DARK,
    "连续色阶（浅色）": SEQUENTIAL,
    "连续色阶（深色）": SEQUENTIAL_DARK,
}


def check_palette(name: str) -> list[str]:
    """Return the colour list behind a palette-check name."""
    return [t.value for t in PALETTES[name]]


NODE_CANDIDATES = (
    "/workspace/bounty-work/.node22/bin/node",
    "/usr/local/bin/node",
    "/usr/bin/node",
)


def find_node() -> str | None:
    """A node binary from PATH, $BRAND_NODE, or a known local install."""
    import os

    for candidate in (os.environ.get("BRAND_NODE"), shutil.which("node"), *NODE_CANDIDATES):
        if candidate and Path(candidate).exists():
            return candidate
    return None


def run_style_dictionary() -> tuple[bool, str]:
    """Build CSS custom properties with Style Dictionary (node required)."""
    node = find_node()
    if node is None:
        return False, "node not found; install node 20+ or set BRAND_NODE"
    config = ROOT / "style-dictionary.config.json"
    cli = ROOT / "node_modules/style-dictionary/bin/style-dictionary.js"
    if not cli.exists():
        return False, "style-dictionary not installed; run npm i style-dictionary@4"
    proc = subprocess.run(
        [node, str(cli), "build", "--config", str(config)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=180,
    )
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-3:]
    return proc.returncode == 0, " / ".join(tail)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-sd", action="store_true", help="skip the Style Dictionary build")
    args = parser.parse_args()

    for directory in (OUT, DOCS, TOKENS):
        directory.mkdir(parents=True, exist_ok=True)

    document = dump(str(TOKENS / "color.tokens.json"))
    token_count = len(list(_walk(document)))

    cells = build_matrix()
    stats = summary(cells)
    to_csv(str(OUT / "contrast-matrix.csv"), cells)
    to_matrix_csv(str(OUT / "contrast-matrix-wide.csv"), cells)

    cat_checks = (
        palette_check(check_palette("分类色板（浅色）"), "分类色板（浅色）"),
        palette_check(check_palette("分类色板（深色）"), "分类色板（深色）"),
    )
    seq_checks = (
        palette_check(check_palette("连续色阶（浅色）"), "连续色阶（浅色）"),
        palette_check(check_palette("连续色阶（深色）"), "连续色阶（深色）"),
    )
    write_cvd_csv(OUT / "cvd-checks.csv", cat_checks + seq_checks)

    figures = render_all(str(OUT), cells)

    (OUT / "brand-color-spec.svg").write_text(build_svg(), encoding="utf-8")

    (DOCS / "color-chapter.md").write_text(build_chapter(cells, cat_checks, seq_checks), encoding="utf-8")
    (DOCS / "revision-diff.md").write_text(build_revision_diff(cat_checks[0].worst), encoding="utf-8")

    print(f"tokens   : {token_count} colour tokens -> tokens/color.tokens.json")
    print(f"matrix   : {stats['total']} cells, body {stats['body']}, large-only {stats['large_only']}, forbidden {stats['forbidden']}")
    print(f"cvd      : categorical min adjacent dE00 "
          f"{cat_checks[0].worst:.1f} (light), {cat_checks[1].worst:.1f} (dark)")
    print(f"figures  : {len(figures)} PNG + brand-color-spec.svg -> out/")
    print("chapter  : docs/color-chapter.md, docs/revision-diff.md")

    if not args.skip_sd:
        ok, message = run_style_dictionary()
        print(f"sdict    : {'ok' if ok else 'SKIPPED/FAILED'} — {message}")
        if not ok:
            return 3
    return 0


def _walk(document: dict) -> list[tuple[str, dict]]:
    from colorlab.tokens import walk

    return walk(document)


if __name__ == "__main__":
    sys.exit(main())
