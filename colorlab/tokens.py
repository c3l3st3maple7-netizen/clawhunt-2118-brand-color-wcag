"""W3C Design Tokens (DTCG) serialisation of the brand colour system.

The output follows the DTCG draft format that Style Dictionary v4 reads
natively: every leaf carries ``$type: "color"`` and a ``$value`` of
``#RRGGBB``, and the tool-specific numbers (RGB triplet, WCAG ratio against
white) live under ``$extensions`` so a standard build ignores them.

Style Dictionary check (run in CI and in ``scripts/build_all.py``):

    npx style-dictionary build --config style-dictionary.config.json
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from brand.system import ALL_TOKENS, Token
from colorlab.wcag import contrast_ratio, parse_hex, round_ratio

DTCG_VERSION = "2025.10"
NAMESPACE = "brand.colour"


def _leaf(token: Token) -> dict[str, Any]:
    rgb = parse_hex(token.value)
    return {
        "$type": "color",
        "$value": token.value,
        "$description": token.usage,
        "$extensions": {
            NAMESPACE: {
                "rgb": list(rgb),
                "cssRgb": f"rgb({rgb[0]}, {rgb[1]}, {rgb[2]})",
                "contrastOnWhite": round_ratio(contrast_ratio(token.value, "#FFFFFF")),
                "family": token.family,
                "issuedIn": "S6-BRAND-002",
            }
        },
    }


def build_tokens() -> dict[str, Any]:
    """Build the nested DTCG token tree for every colour token.

    The token name ``color.brand.primary`` becomes the path ``color.brand.primary``
    in the document (one ``color`` root, not two), so Style Dictionary emits
    ``--color-brand-primary`` — the name the chapter and the ticket use.
    """
    root: dict[str, Any] = {}
    for token in ALL_TOKENS:
        parts = token.name.split(".")
        if parts[0] != "color" or len(parts) < 3:
            raise ValueError(f"token {token.name!r} must look like 'color.<role>.<name>'")
        node = root
        for part in parts[1:-1]:
            child = node.setdefault(part, {})
            if not isinstance(child, dict):
                raise ValueError(f"token path collision at {token.name!r}")
            node = child
        if parts[-1] in node:
            raise ValueError(f"duplicate token {token.name!r}")
        node[parts[-1]] = _leaf(token)
    return {
        "$schema": "https://design-tokens.github.io/community-group/format/",
        "$description": "会员空间平台 brand colour tokens (S6-BRAND-002 revision).",
        "color": root,
    }


def walk(document: dict[str, Any], prefix: str = "") -> list[tuple[str, dict[str, Any]]]:
    """Yield ``(dotted name, leaf)`` for every token leaf, in document order."""
    out: list[tuple[str, dict[str, Any]]] = []
    for key, value in document.items():
        if key.startswith("$"):
            continue
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict) and "$value" in value:
            out.append((path, value))
        elif isinstance(value, dict):
            out.extend(walk(value, path))
        else:
            raise ValueError(f"unexpected node at {path}")
    return out


def dump(path: str) -> dict[str, Any]:
    """Write the token tree as pretty JSON and return it."""
    document = build_tokens()
    with Path(path).open("w", encoding="utf-8") as handle:
        json.dump(document, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return document
